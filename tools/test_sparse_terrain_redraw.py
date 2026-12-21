#!/usr/bin/env python3
"""Production sparse draw mask vs full refresh, including all 3x3 masks."""
from pathlib import Path
import re
import subprocess
import tempfile

s=(Path(__file__).resolve().parents[1]/"src/main.c").read_text()
m=re.search(r"static void draw_terrain_batch\([^)]*\) \{.*?\n\}",s,re.S)
assert m, "sparse terrain batch not wired; shipping hit/flood redraw bounding rectangles"
template=r"""
#include <stdint.h>
#include <stdio.h>
#include <assert.h>
#include <string.h>
typedef int16_t s16; typedef uint16_t u16; typedef uint8_t u8;
enum {W=8,H=8};
static u8 paints[H][W];
static void draw_cell(u8 x,u8 y){
  assert(x<W&&y<H);
  assert(!paints[y][x]); paints[y][x]=1;
}
/* actual */
static int changed(const u8 *rows, int side,int x,int y){
  return x>=0&&x<side&&y>=0&&y<side&&(rows[y]&(1u<<x));
}
int main(void){
  unsigned cases=0,full=0,dirty=0,small=0;
  for(int side=5;side<=7;side+=2) {
    unsigned n=side==5?512:8192;
    for(unsigned k=0;k<n;k++) {
      u8 rows[7]={0}; unsigned q=k, state=k*1664525u+1013904223u;
      for(int y=1;y+1<side;y++) {
        if(side==7) {state=state*1664525u+1013904223u; q=state>>27;}
        rows[y]=(u8)((q&((1u<<(side-2))-1u))<<1);
        if(side==5) q>>=3;
      }
      for(int top=-3;top<=8;top++)for(int left=-3;left<=8;left++){
        memset(paints,0,sizeof paints);
        u8 clipped[7];
        memcpy(clipped,rows,sizeof clipped);
        for (int sy=0;sy<side;sy++)for(int sx=0;sx<side;sx++)
          if(left+sx<0||left+sx>=W||top+sy<0||top+sy>=H)
            clipped[sy]&=(u8)~(1u<<sx);
        draw_terrain_batch(left,top,clipped,side);
        unsigned hits=0;
        for(int y=0;y<H;y++)for(int x=0;x<W;x++){
          int xx=x-left, yy=y-top;
          int need=changed(clipped,side,xx,yy)||changed(clipped,side,xx-1,yy)||
                   changed(clipped,side,xx+1,yy)||changed(clipped,side,xx,yy-1)||
                   changed(clipped,side,xx,yy+1);
          assert(paints[y][x]==need);
          full+=(unsigned)(xx>=0&&yy>=0&&xx<side&&yy<side);
          hits+=paints[y][x];
        }
        dirty+=hits;small+=hits==5;
        cases++;
      }
    }
  }
  printf("PASS %u sparse terrain masks and clipped origins, %u -> %u cell paint calls, %u five-cell cases\n",cases,full,dirty,small);
}
"""
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/"q.c"; exe=Path(tmp)/"q";f.write_text(template.replace("/* actual */",m[0]))
    subprocess.run(["cc","-O2","-Wall","-Wextra","-Werror",str(f),"-o",str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
