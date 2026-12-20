#!/usr/bin/env python3
"""The first scent mark and different physical tiles trigger feedback."""
from pathlib import Path
import os
import re
import subprocess
import tempfile

s=(Path(__file__).resolve().parents[1]/"src/main.c").read_text()
m=re.search(r"static u8 eye_scent_cell\([^)]*\)\s*\{.*?\n\}",s,re.S)
assert m, "physical scent tile identity is missing"
assert "eye_scent_cell(cxv, cyv, &prevcell)" in s and "prevcell = 0xFFFFu" in s
fixture=r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
typedef uint8_t u8; typedef uint16_t u16;
static u8 ph[96][128];
/* BODY */
int main(void) {
  u16 last=0xFFFFu;
  /* (0,0) used to alias the uninitialized key, and (0,7)/(1,0)
     collided in the old x*7+y key, including after changing pilots. */
  assert(eye_scent_cell(0,0,&last));
  assert(!eye_scent_cell(0,0,&last));
  assert(eye_scent_cell(0,7,&last));
  assert(eye_scent_cell(1,0,&last));
  assert(!eye_scent_cell(1,0,&last));
  ph[0][1]=1;
  assert(!eye_scent_cell(1,0,&last) && ph[0][1]==255);
  for(u8 y=0;y<96;y++) for(u8 x=0;x<128;x++) {
    assert(eye_scent_cell(x,y,&last) && ph[y][x]==255);
    assert(!eye_scent_cell(x,y,&last));
  }
  puts("12,288 physical scent cells, first mark, aliased old keys and held refill verified");
  return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    unit=Path(temp)/"test.c"; binary=Path(temp)/"test"
    unit.write_text(fixture.replace("/* BODY */",m[0]))
    subprocess.run([os.environ.get("HOSTCC","cc"),"-std=c99","-Wall","-Wextra","-Werror",unit,"-o",binary],check=True)
    subprocess.run([binary],check=True)
