#!/usr/bin/env python3
"""Compile the real GBA tile ring, terrain and decor functions.
A full rebuild is the oracle; camera updates must touch only new cells.
"""
from pathlib import Path
import os, re, shlex, subprocess, tempfile
root = Path(__file__).resolve().parents[1]
source = (root / "src/main.c").read_text()
def grab(name):
    m = re.search(r"static (?:void|u8) "+name+r"\([^)]*\)\s*\{", source)
    assert m, name
    end, depth = m.end(), 1
    while depth:
        depth += (source[end] == "{") - (source[end] == "}")
        end += 1
    return source[m.start():end] + "\n"
fixture = r"""
#include <stdint.h>
#include <assert.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8; typedef uint16_t u16; typedef int8_t s8; typedef int16_t s16;
#define W mw
#define H mh
#define TB 16
#define DEC 340
#define O(x) 0
static u8 mw,mh,wx0,wy0,emode,nestx[2],nesty[2];
static s16 scx,scy;
static u8 hgt[96][128],food[96][128],ph[96][128];
static u16 BGMAP0[1024],BGMAP2[1024];
static unsigned draws, win_checks;
static u16 world_interior_flip(u8 h,u8 c,u8 x,u8 y) {
  return (u16)(c ? 0 : ((h+x+y)&3u)<<10);
}
static void emp_dec(u8 x,u8 y) {
  assert(x<W && y<H);
  BGMAP2[(y&31)*32+(x&31)] = (u16)(1+x+y*128);
}
static uint32_t rng=0x7f315c20;
static uint32_t next(void){rng^=rng<<13;rng^=rng>>17;rng^=rng<<5;return rng;}
"""
tests = r"""
static void check_padding(void) {
  for(unsigned y=wy0;y<(unsigned)wy0+32;y++)
    for(unsigned x=wx0;x<(unsigned)wx0+32;x++)
      if(x>=W||y>=H) {
        unsigned slot=(y&31)*32+(x&31);
        assert(BGMAP0[slot]==(TB|(11<<12)));
        assert(BGMAP2[slot]==0);
        draw_dec((u8)x,(u8)y);
        assert(BGMAP2[slot]==0);
      }
}
int main(void) {
  u16 a[1024], b[1024];
  unsigned cases=0;
  for(W=32;W<=96;W+=8) for(H=32;H<=96;H+=8) for(emode=0;emode<2;emode++){
    memset(hgt,0xA5,sizeof hgt);memset(food,0xFF,sizeof food);memset(ph,0xFF,sizeof ph);
    nestx[0]=3; nesty[0]=3; nestx[1]=(u8)(W-4); nesty[1]=(u8)(H-4);
    for(unsigned y=0;y<H;y++)for(unsigned x=0;x<W;x++){
      hgt[y][x]=(u8)(next()&3u);food[y][x]=(u8)(next()%5u==0);ph[y][x]=(u8)next();
    }
    scx=scy=0;draws=0;win_all();assert(draws==1024);check_padding();
    for(unsigned k=0;k<100;k++){
      unsigned ox=wx0,oy=wy0;
      unsigned tx=k%4==0?(unsigned)W-30u:k%4==1?0u:next()%((unsigned)W-29u);
      unsigned ty=k%4==0?(unsigned)H-17u:k%4==1?0u:next()%((unsigned)H-16u);
      unsigned dx=ox>tx?ox-tx:tx-ox,dy=oy>ty?oy-ty:ty-oy;
      unsigned overlap=(dx<32?32-dx:0)*(dy<32?32-dy:0);
      scx=(s16)(tx*8);scy=(s16)(ty*8);draws=win_checks=0;win_sync();
      assert(wx0==tx&&wy0==ty);
      assert(draws==1024-overlap); assert(!win_checks);
      check_padding();
      memcpy(a,BGMAP0,sizeof a);memcpy(b,BGMAP2,sizeof b);
      memset(BGMAP0,0xFF,sizeof BGMAP0);memset(BGMAP2,0xFF,sizeof BGMAP2);
      win_all();
      assert(!memcmp(a,BGMAP0,sizeof a));assert(!memcmp(b,BGMAP2,sizeof b));
      ++cases;
    }
  }
  printf("GBA tile ring: %u camera moves match full redraw; exact exposed-cell budget, zero redundant window checks, padding PASS\n",cases);
  return 0;
}
"""
draw=grab("draw_cell_visible").replace("{","{ ++draws;",1)
program=fixture+grab("dist")+grab("inwin").replace("{","{ ++win_checks;",1)+grab("draw_dec_at")+grab("draw_dec")+grab("sstate")+draw+grab("win_row")+grab("win_all")+grab("win_sync")+tests
with tempfile.TemporaryDirectory() as tmp:
    src=Path(tmp)/"ring.c"; exe=Path(tmp)/"ring"
    src.write_text(program)
    subprocess.run(shlex.split(os.environ.get("HOSTCC","cc"))+
        ["-std=c99","-O2","-Wall","-Wextra","-Werror","-pedantic",str(src),"-o",str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
