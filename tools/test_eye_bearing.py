#!/usr/bin/env python3
"""Cross-check production coordinates against the original 64-point compass."""
import pathlib
import re
import subprocess
import tempfile
p = pathlib.Path
source = p('src/main.c').read_text()
declaration = source.split('static const s16 SINT[256]',1)[1].split('};',1)[0]
body = source.split('static u8 bearing(',1)[1].split('static u8 eye_mark_column',1)[0]
code = '''
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
typedef uint8_t u8;
typedef int16_t s16;
typedef int32_t s32;
static const s16 SINT[256]''' + declaration + '''};
static u8 bearing(''' + body + '''
static u8 lin(s16 x,s16 y) {
  s32 best=-2147483647; u8 j=0;
  for (unsigned a=0;a<256;a+=4) {
    s32 v=(s32)x*SINT[(a+64)&255]+(s32)y*SINT[a];
    if(v>best) best=v,j=(u8)a;
  }
  return j;
}
static int n;
static void check(s16 x,s16 y) {
  ++n;
  if (lin(x,y)!=bearing(x,y)) {
    fprintf(stderr,"bearing mismatch x=%d y=%d old=%u new=%u\\n",x,y,lin(x,y),bearing(x,y));
    exit(1);
  }
}
int main(void) {
  for(int a=0;a<256;++a)
    if(SINT[(a+128)&255]!=-SINT[a] || SINT[(128-a)&255]!=SINT[a]) return 2;
  for(int i=-320;i<=320;++i) for(int j=-320;j<=320;++j) check(i,j);
  for(int k=0;k<16;k++) {
    const int dx=SINT[64+k*4]-SINT[68+k*4];
    const int dy=SINT[4+k*4]-SINT[k*4];
    if(dx<=0 || dy<=0) return 3;
    if(k<15 && dx*(SINT[8+k*4]-SINT[4+k*4])>=dy*(SINT[68+k*4]-SINT[72+k*4])) return 4;
    for(int x=0;x<=32768;x+=79) {
      int y=x*dx/dy;
      for(int j=y-1;j<=y+1;j++) if(j>=0 && j<=32768) {
        if(x<=32767 && j<=32767) check(x,j);
        if(j<=32767) check(-x,j);
        check(-x,-j);
        if(x<=32767) check(x,-j);
      }
    }
  }
  check(-32768,-32768);check(32767,32767);check(0,-32768);check(-32768,0);
  printf("%d production bearing results match the original, including ties and wrap\\n",n);
}
'''
with tempfile.TemporaryDirectory() as temp:
    src=p(temp)/'test.c'; src.write_text(code)
    exe=str(src.with_suffix(''))
    subprocess.run(['cc','-O2','-std=c99','-Wall','-Wextra','-Werror',str(src),'-o',exe],check=True)
    subprocess.run([exe],check=True)
assert re.search(r'while \(lo < hi\)',body), 'production still traverses 64 headings'
