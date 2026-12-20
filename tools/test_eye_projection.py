#!/usr/bin/env python3
"""Check the actual native affine scanline routine against BIP14's formula."""
import pathlib, re, subprocess, tempfile
main = pathlib.Path('src/main.c').read_text()
assert "m7_plane_key" in main and "m7_plane_slot" in main, "no exact per-buffer affine reuse"
body = main.split('IWRAM static void m7_project(',1)[1].split('\nstatic void m7_build',1)[0]
sky = re.search(r"static void m7_sky\([^)]*\)\s*\{[^\n]+\}",main)[0]
test = '''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
typedef int16_t s16;
typedef int32_t s32;
typedef struct { u32 ab,cd; s32 x,y; } M7;
enum { EYE_CHASE_START=47, FY0=65, FY1=128 };
static s16 fox,foy,SINT[256];
#define SKYC 0x4000000
static M7 m7t[2][161];
typedef struct { u32 xy, origin; u16 lens; } M7PlaneKey;
static M7PlaneKey m7_plane_key[2];
static u8 m7_plane_slot(const M7 *t){return t==m7t[0]?0:t==m7t[1]?1:2;}

static u16 chase_k[FY1-EYE_CHASE_START],chase_q[FY1-EYE_CHASE_START];
static u16 KK[FY1],KQ[FY1];
static void old(M7 *t,u8 ang,s16 fx,s16 fy,u8 chase) {
  s32 cs=SINT[(ang+64)&255], sn=SINT[ang], bx=((s32)fx - fox * 256)*8,
      by=((s32)fy - foy * 256)*8,K,q,pa,pc;
  for (u8 y=chase?EYE_CHASE_START:FY0;y<FY1;y++) {
    K=chase?chase_k[y-EYE_CHASE_START]:KK[y];
    q=chase?chase_q[y-EYE_CHASE_START]:KQ[y];
    pa=(-q*sn)>>16; pc=(q*cs)>>16;
    t[y].ab=(u16)pa; t[y].cd=(u16)pc;
    t[y].x=bx+((K*cs)>>8)-pa*120+(pa>>1);
    t[y].y=by+((K*sn)>>8)-pc*120+(pc>>1);
  }
}
static void m7_project(''' + body + '\n' + sky + '''
int main(void) {
    M7 a[161],b[161];
    int runs=0;
    for(int i=0;i<256;i++) SINT[i]=(i==0)?256:(i==64)?-256:(i*71%511)-255;
    for(int i=0;i<FY1;i++) KK[i]=129024/(i>64?2*i-127:1), KQ[i]=KK[i]*4/3;
    for(int i=0;i<FY1-EYE_CHASE_START;i++) chase_k[i]=15000/(i+3),chase_q[i]=chase_k[i]*4/3;
    for(int chase=0;chase<2;chase++) for(int ang=0;ang<256;ang++)
      for(int p=0;p<32;p++) {
        fox=-36+p*3; foy=-31+p*4;
        memset(a,0x55,sizeof(a)); memset(b,0x55,sizeof(b));
        old(a,ang,-17+p*777,-19+p*555,chase);
        m7_project(b,ang,-17+p*777,-19+p*555,chase);
        if(memcmp(a,b,sizeof(a))) return fprintf(stderr,"affine mismatch %d %d %d\\n",chase,ang,p),1;
        runs++;
      }
    for(int slot=0;slot<2;slot++) {
      M7 *m=m7t[slot];
      fox=-32;foy=17;
      m7_sky(m); memcpy(a,m,sizeof a);
      m7_project(m,32,1210,4851,slot);
      old(a,32,1210,4851,slot);
      if(memcmp(a,m,sizeof a)) return fprintf(stderr,"initial keyed projection differs\\n"),1;
      m[FY0].x=-123456789;
      m7_project(m,32,1210,4851,slot);
      if(m[FY0].x!=-123456789) return fprintf(stderr,"unchanged page was rebuilt\\n"),1;
      // Keep all other inputs constant while changing lens, heading, x, y
      // and recenter origin. Each individual key must force regeneration.
      for(int which=0;which<5;which++) {
        int lens=slot, ang=32, x=1210, y=4851;
        fox=-32;foy=17;
        m7_sky(m); m7_project(m,ang,x,y,lens);
        memcpy(a,m,sizeof a); m[FY0].x=-123456789;
        if(which==0) lens^=1; else if(which==1) ang++;
        else if(which==2) x++; else if(which==3) y++; else fox++;
        old(a,ang,x,y,lens); m7_project(m,ang,x,y,lens);
        if(memcmp(a,m,sizeof a)) return fprintf(stderr,"missed invalidation %d\\n",which),1;
      }
      m7_sky(m); memcpy(a,m,sizeof a);
      old(a,32,1210,4851,slot);
      m7_project(m,32,1210,4851,slot);
      if(memcmp(a,m,sizeof a)) return fprintf(stderr,"sky clear did not invalidate\\n"),1;
    }
    printf("%d affine scanline tables match the old math and leave guard rows unchanged\\n",runs);
    return 0;
}
'''
with tempfile.TemporaryDirectory() as temp:
    p=pathlib.Path(temp)/'test.c'; p.write_text(test)
    exe=str(p.with_suffix(''))
    subprocess.run(['cc','-std=c99','-O2','-Wall','-Wextra','-Werror',str(p),'-o',exe],check=True)
    subprocess.run([exe],check=True)
loop = body.split('for (',1)[1]
assert not re.search(r'\bchase\b',loop), 'camera selection still occurs inside the hot scanline loop'
