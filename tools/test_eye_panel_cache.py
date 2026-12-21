#!/usr/bin/env python3
"""Check the compiled real ANT.EYE panel for cache hits and changing hazards."""
from pathlib import Path
import os
import re
import subprocess
import tempfile

s=(Path(__file__).resolve().parents[1]/"src/main.c").read_text()
panel=re.search(r"static void eye_panel\([^)]*\)\s*\{.*?\n\}",s,re.S)
assert panel
next_view = re.search(r"static u8 eye_next_view\([^)]*\)\s*\{.*?\n\}", s, re.S)
assert next_view
assert "eye_panel_valid = eye_compass_valid = 0;" in s
fixture=r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32; typedef int32_t s32;
#define MAXA 48
enum { EA_CLEAR, EA_EDGE, EA_WATER, EA_CLIFF, EA_HOME, EA_QUEEN, EA_ENEMY, EA_FOOD };
static u8 mana,stock[2],qhp[2],emsgt,emsgc,ehas_f,mp_on,actual_ahead,eye_panel_valid,eye_panel_ink;
static const char *emsg, *eye_panel_hint;
static u32 eye_panel_last, writes;
static struct { u8 alive,carry; } ant[MAXA];
static u16 bg[640];
static u8 eye_ahead(s32 px,s32 py,u8 fa){(void)px;(void)py;(void)fa;return actual_ahead;}
static void pc(u8 x,u8 y,char c,u8 p){assert(x<32&&y<20); bg[y*32+x]=(u16)((u8)c|(p<<8)); writes++;}
static void ps(u8 x,u8 y,const char*s,u8 p){while(*s)pc(x++,y,*s++,p);}
static void psx(u8 x,u8 y,const char*s,u8 p){while(*s&&x<30)pc(x++,y,*s++,p);}
static void pn(u8 x,u8 y,u8 n,u8 p){pc(x,y,'0'+n/10,p);pc(x+1,y,'0'+n%10,p);}
static void ov_fill(u16 t,u8 p,u8 y0,u8 y1){
 for(u8 y=y0;y<=y1;y++)for(u8 x=0;x<32;x++)pc(x,y,(char)t,p);
}
/* PANEL */
static u8 live[MAXA + 1];
static u8 eye_viewable(u8 i){assert(i <= MAXA); return live[i];}
/* NEXT_VIEW */
int main(void){
  live[MAXA]=1;
  assert(eye_next_view(MAXA)==MAXA);
  live[0]=live[MAXA-1]=1;
  assert(eye_next_view(MAXA)==0);
  assert(eye_next_view(0)==MAXA-1);
  assert(eye_next_view(MAXA-1)==MAXA);
  live[MAXA]=0;
  assert(eye_next_view(MAXA-1)==0);
  live[0]=0;
  assert(eye_next_view(MAXA-1)==MAXA-1);
  live[MAXA-1]=0;
  assert(eye_next_view(MAXA)==MAXA);

  u16 expected[128]; u32 misses=0;
  for(u16 i=0;i<4096;i++){
    u8 ant_id=(i&1)?0:MAXA, hp=(i>>1)&3, scent=(i>>2)&1;
    ant[0].alive=(i>>3)&1; ant[0].carry=(i>>4)&1; actual_ahead=(i>>5)&7;
    qhp[0]=!(i&16); ehas_f=(i>>8)&1; emsgt=(i>>9)&1; emsgc=(i>>10)&1?13:8;
    mana=(u8)((i*17u)%100u); stock[0]=(u8)((i*41u)%100u); mp_on=(i>>10)&1?2:1;
    emsg=i&2?"SPLASH":"BERRIES HOME";
    eye_panel(ant_id,hp,scent,0,0,0,(i>>11)&1); memcpy(expected,bg+512,sizeof expected);
    writes=0; eye_panel(ant_id,hp,scent,0,0,0,(i>>11)&1); assert(!writes);
    assert(!memcmp(expected,bg+512,sizeof expected));
    eye_panel_valid=0; eye_panel(ant_id,hp,scent,0,0,0,(i>>11)&1);
    assert(writes>=128 && !memcmp(expected,bg+512,sizeof expected)); misses++;
    for(u16 cell=0;cell<512;cell++) assert(bg[cell]==0);
  }
  ant[0].alive=1; eye_panel_valid=0; writes=0;
  eye_panel(0,3,0,0,0,0,0);
  assert(bg[18*32+18] == (3u|(10u<<8))); // shoulder sidestep icon
  writes=0; eye_panel(0,3,0,0,0,0,1);
  assert(writes>=128 && bg[18*32+18] == (6u|(10u<<8))); // Select orbit icon
  writes=0; eye_panel(0,3,0,0,0,0,1);
  assert(!writes);
  printf("Eye HUD: %lu dirty panel states, stable refresh writes zero, forced redraw exact\n",(unsigned long)misses);
  return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    u=Path(temp)/"test.c";b=Path(temp)/"hud"
    u.write_text(fixture.replace("/* PANEL */",panel[0]).replace("/* NEXT_VIEW */",next_view[0]))
    subprocess.run([os.environ.get("HOSTCC","cc"),"-std=c99","-Wall","-Wextra","-Werror",u,"-o",b],check=True)
    subprocess.run([b],check=True)
