#!/usr/bin/env python3
"""Host proof for the live trail-only renderer against full decoration."""
from pathlib import Path
import re, subprocess, tempfile
s=(Path(__file__).resolve().parents[1]/"src/main.c").read_text()
m=re.search(r"static u16 trail_refresh_tile\([^)]*\) \{.*?\n\}",s,re.S)
assert m, "classic overhead live rows still run full decoration resolution"
t=r"""
#include <stdint.h>
#include <assert.h>
#include <stdio.h>
typedef uint8_t u8; typedef uint16_t u16;
#define DEC 401
/* production */
int main(void){
  unsigned checks=0,prior_writes=0,new_writes=0;
  for(unsigned stable=0;stable<12;stable++)
  for(unsigned old=0;old<3;old++)
  for(unsigned hide=0;hide<2;hide++)
  for(unsigned p=0;p<256;p++){
    u16 fixed=stable? (u16)((stable==1?DEC:(stable==2?DEC+1:DEC+1+stable))|(12u<<12)):0;
    u16 before=fixed?fixed:old? (u16)((DEC+1+old)|(12u<<12)):0;
    u16 expected=fixed?fixed:(!hide&&p>50)?(u16)((DEC+(p>150?3:2))|(12u<<12)):0;
    assert(trail_refresh_tile(before,(u8)p,(u8)hide)==expected);
    checks++;prior_writes++;new_writes+=(before!=expected);
  }
  printf("PASS %u trail/food/nest/option outcomes; old unconditional %u writes, optimized %u in exhaustive fixture\n",checks,prior_writes,new_writes);
}
"""
with tempfile.TemporaryDirectory() as f:
    p=Path(f)/"t.c";p.write_text(t.replace("/* production */",m[0]))
    a=Path(f)/"t";subprocess.run(["cc","-std=c99","-Wall","-Wextra","-Werror",str(p),"-o",str(a)],check=True)
    subprocess.run([str(a)],check=True)
