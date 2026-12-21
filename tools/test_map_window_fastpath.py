#!/usr/bin/env python3
"""Compare production classic map tiles and single-entry ring validation."""
from pathlib import Path
import re, subprocess, tempfile
s=(Path(__file__).resolve().parents[1]/"src/main.c").read_text()
def fn(n):
    m=re.search(r"static (?:void|u8) "+n+r"\([^)]*\) \{(?:.*?\n\}|[^\n]*?\})",s,re.S)
    assert m,n+" missing"
    # One-line functions must not consume the next multi-line function.
    return m[0].splitlines()[0] if m[0].splitlines()[0].endswith("}") else m[0]
spec=r"""
#include <stdint.h>
#include <stdio.h>
#include <assert.h>
#include <string.h>
typedef uint8_t u8;typedef int8_t s8;typedef uint16_t u16;
#define TB 48
#define DEC 340
#define O(v) hide
static u8 hide,wx0,wy0,emode,W,H,nestx[2],nesty[2];
static u8 hgt[96][96],ph[96][96],food[96][96],refs[4];
static u16 BGMAP0[1024],BGMAP2[1024];
static unsigned checked, old_checks;
static u16 world_interior_flip(u8 h,u8 c,u8 x,u8 y){return (h&&!c&&((x*7+y*3)&1))?1024:0;}
static void emp_dec(u8 x,u8 y){BGMAP2[(y&31)*32+(x&31)]=(u16)(x+y+1);}
"""
tail=r"""
static void previous_draw_cell(u8 x,u8 y) {
  old_checks++;
  if(!((u8)(x-wx0)<32&&(u8)(y-wy0)<32))return;
  unsigned i=(y&31)*32+(x&31);
  if(x>=W||y>=H){BGMAP0[i]=TB|(11<<12); BGMAP2[i]=0;return;}
  u8 h=hgt[y][x];
  u16 c=(u16)(sstate(h,x,y-1)+3*sstate(h,x+1,y)+9*sstate(h,x,y+1)+27*sstate(h,x-1,y));
  BGMAP0[i]=(u16)((TB+h*81+c)|(11<<12)|world_interior_flip(h,c,x,y));
  old_checks++;
  if(emode){emp_dec(x,y);return;}
  u16 t=0;
  for(int n=0;n<2;n++)if(dist(x,nestx[n])<=1&&dist(y,nesty[n])<=1)t=DEC+4+(y+1-nesty[n])*3+x+1-nestx[n];
  if(!t)t=food[y][x]&&hgt[y][x]?DEC+((x^y)&1):!hide&&ph[y][x]>150?DEC+3:!hide&&ph[y][x]>50?DEC+2:0;
  BGMAP2[i]= t ? (u16)(t|(12<<12)) : 0;
}
int main(void){
  u16 old0[1024], old2[1024];
  unsigned maps=0;
  for(int w=32;w<=96;w+=8)for(int hh=32;hh<=96;hh+=8)
  for(int k=0;k<4;k++) {
    W=w;H=hh;emode=k==3; hide=k==1;
    nestx[0]=4; nesty[0]=H-6; nestx[1]=W-5; nesty[1]=5;
    wx0=k==0?0:W-30; wy0=k==0?0:H-19;
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
      hgt[y][x]=(x+3*y)%4;food[y][x]=(x*y%5)==0;ph[y][x]=(x*y)%255;
    }
    memset(BGMAP0,0x9a,sizeof BGMAP0);memset(BGMAP2,0x78,sizeof BGMAP2);
    for(int y=wy0;y<wy0+33;y++)for(int x=wx0;x<wx0+33;x++)previous_draw_cell(x,y);
    memcpy(old0,BGMAP0,sizeof old0);memcpy(old2,BGMAP2,sizeof old2);
    memset(BGMAP0,0x9a,sizeof BGMAP0);memset(BGMAP2,0x78,sizeof BGMAP2);
    for(int y=wy0;y<wy0+33;y++)for(int x=wx0;x<wx0+33;x++)draw_cell(x,y);
    assert(!memcmp(old0,BGMAP0,sizeof old0));assert(!memcmp(old2,BGMAP2,sizeof old2));maps++;
  }
  assert(checked==(unsigned)maps*33*33 && old_checks>checked);
  printf("PASS %u map windows / %u exact tile bytes, win checks %u -> %u\n",maps,maps*4096,old_checks,checked);
}
"""
# Preserve order: helpers use the same map guards as shipping draw cells.
lines=[fn(n) for n in ("dist","inwin","draw_dec_at","sstate","draw_cell_visible","draw_cell")]
lines[1]=lines[1].replace("{","{ checked++;",1)
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/"test.c";bin=Path(d)/"proof"
    p.write_text(spec.replace(",refs[4]","")+"\n".join(lines)+"\n"+tail)
    subprocess.run(["cc","-O2","-Wall","-Wextra","-Werror",str(p),"-o",str(bin)],check=True)
    subprocess.run([str(bin)],check=True)
