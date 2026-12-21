#!/usr/bin/env python3
"""Check production footprint claims, terrain checks and clipping exhaustively."""
from pathlib import Path
import re
import subprocess
import tempfile

source = (Path(__file__).resolve().parents[1]/"src/main.c").read_text()
def read(name):
    return re.search(r"static u8 "+name+r"\([^)]*\) \{.*?\n\}",source,re.S)[0]

FIXTURE = r"""
#include <stdio.h>
#include <stdint.h>
#include <assert.h>
typedef int32_t s32;
typedef int16_t s16;
typedef int8_t s8;
typedef uint8_t u8;
#define W 5
#define H 5
static u8 hgt[H][W];
static unsigned queries, orig_queries;
static u8 can_go_real(u8 x, u8 y, s8 dx, s8 dy);
/* can_go */
static u8 can_go(u8 x,u8 y,s8 dx,s8 dy) {queries++; return can_go_real(x,y,dx,dy);}
/* eye_space */
static u8 old_space(s32 px,s32 py,u8 from_x,u8 from_y) {
    s16 x0=(px-40)>>8,x1=(px+40)>>8,y0=(py-40)>>8,y1=(py+40)>>8;
    if (x0<0 || y0<0 || x1>=W || y1>=H) return 0;
    s16 x[4]={x0,x1,x0,x1}, y[4]={y0,y0,y1,y1};
    for (unsigned i=0;i<4;i++){
        orig_queries++;
        if(!can_go_real(from_x,from_y,x[i]-from_x,y[i]-from_y))return 0;
    }
    return 1;
}
int main(void) {
    unsigned n=0,oq=0,nq=0, center=0,edge=0,corner=0;
    const int delta[]={-41,-40,0,39,40,41,127,215,216,255,256,295,297};
    for(unsigned mask=0;mask<1024;mask++) {
        unsigned v=mask+5;
        for(int y=0;y<H;y++)for(int x=0;x<W;x++){
            v=v*1664525u+1013904223u;
            hgt[y][x]=v>>30;
        }
        for(int y=0;y<H;y++)for(int x=0;x<W;x++)
        for(unsigned a=0;a<sizeof(delta)/sizeof(*delta);a++)
        for(unsigned b=0;b<sizeof(delta)/sizeof(*delta);b++){
            int px=x*256+delta[a], py=y*256+delta[b];
            queries=orig_queries=0;
            u8 expected=old_space(px,py,x,y);
            assert(eye_space(px,py,x,y)==expected);
            assert(queries<=orig_queries);
            oq+=orig_queries;nq+=queries;n++;
            if(expected) {
                unsigned u=1+(((px-40)>>8)!=((px+40)>>8));
                unsigned v=1+(((py-40)>>8)!=((py+40)>>8));
                assert(queries==u*v);
                if(u*v==1)center++; else if(u*v==2)edge++; else corner++;
            }
        }
    }
    printf("PASS %u footprint decisions; terrain reads %u -> %u; accepted %u single-cell, %u two-cell, %u corner\n",n,oq,nq,center,edge,corner);
}
"""
raw=read("can_go").replace("static u8 can_go(","static u8 can_go_real(",1)
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/"q.c"; exe=Path(tmp)/"q"
    f.write_text(FIXTURE.replace("/* can_go */",raw).replace("/* eye_space */",read("eye_space")))
    subprocess.run(["cc","-O2","-Wall","-Wextra","-Werror",str(f),"-o",str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
