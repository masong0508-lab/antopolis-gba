#!/usr/bin/env python3
"""Compile production tail fragment, audit exact shadow OAM and write counts."""
from pathlib import Path
import os, re, subprocess

root = Path(__file__).resolve().parents[1]
src = (root / 'src/main.c').read_text()
fragment = src.split('// Emitted slots already have a fresh attribute 0.', 1)[1].split('\n}', 1)[0]
fragment = fragment[fragment.index('\n')+1:]
decl = re.search(r'^static u8 eye_tail_live\s*=.*?;',src,re.M)
state = decl.group(0) if decl else 'static u8 eye_tail_live;'
# Count the production stores, retaining each target and value. The four-
# way chained assignment in the old path is replaced by a helper per store.
fragment = fragment.replace("*p = 0x200;", "clear(*p);")
fragment = re.sub(r'(p(?:\[\d+\])?(?:\s*=\s*p\[\d+\])*)\s*=\s*0x200;',
                  lambda m: ' '.join(f'clear({s.strip() if s.strip() != "p" else "*p"});' for s in m[1].split('=')), fragment)
code = r"""
#include <stdint.h>
#include <stdio.h>
#include <assert.h>
#include <string.h>
typedef uint16_t u16;
typedef uint8_t u8;
static u16 oam[512], ref[512];
static unsigned stores;
#define clear(word) do { (word) = 0x200; ++stores; } while (0)
""" + state + "\nstatic void tail(u8 eslot) {\n" + fragment + "\n}\n" + r"""
static unsigned render(unsigned end) {
    unsigned i, j;
    for (i=0;i<end;i++) for(j=0;j<3;j++) oam[i*4+j] = ref[i*4+j]=(u16)((i*17+j*29)^0x3aa);
    for (i=end;i<128;i++) ref[i*4]=0x200;
    stores=0; tail((u8)end);
    assert(!memcmp(oam,ref,sizeof(oam)));
    return stores;
}
int main(void) {
    unsigned prev, now, i, before = 0, after = 0;
    for(prev=0;prev<=128;prev++) for(now=0;now<=128;now++) {
        for(i=0;i<512;i++) oam[i]=ref[i]=(u16)(i*41+33);
        eye_tail_live=128;
        assert(render(prev)==128-prev);
        unsigned count=render(now);
        before += 128-now;
        after += count;
        assert(count==(prev>now?prev-now:0));
    }
    printf("ANT EYE OAM: 16641 count pairs; all 1024 bytes exact on each transition; redundant-hide writes %u -> %u\n",before,after);
    return 0;
}
"""
build = root / 'build'
build.mkdir(exist_ok=True)
c = build / 'test_eye_sprite_tail_cache.c'; c.write_text(code)
exe = build / 'test_eye_sprite_tail_cache'
subprocess.run([os.environ.get('HOSTCC','cc'),'-std=c99','-O2','-Wall','-Wextra','-Werror',str(c),'-o',str(exe)],check=True)
subprocess.run([str(exe)],check=True)
