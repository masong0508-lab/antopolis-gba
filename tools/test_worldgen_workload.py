#!/usr/bin/env python3
"""Compile shipping world-generation code against its frozen previous
implementation. Compare exact output and count actual cell visits.
Counters exist only in this host fixture, never in the cartridge."""
from pathlib import Path
import os, re, shlex, subprocess, tempfile
root = Path(__file__).resolve().parents[1]
source = (root / "src/food_patch.h").read_text()
match = re.search(r"static uint8_t food_patch_pick\([\s\S]*?\n\}", source)
assert match, "shipping function missing"
actual = match.group()
assert actual.count("cells[(uint16_t)y*width+x]") == 3
actual = actual.replace("cells[(uint16_t)y*width+x]", "(visits++,cells[(uint16_t)y*width+x])")

preamble = r"""
#include <stdint.h>
#include <assert.h>
#include <stdio.h>
#include <string.h>
#define FOOD_PATCH_LIMIT 16u
#define TERRAIN_SIZE 32
#define BANKED
static unsigned long visits;
static uint32_t seed=0x23ef568a;
static uint32_t rng(void){ seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed; }
"""
reference = r"""
static uint8_t previous(const char *cells, uint8_t width,
                               uint8_t height, uint8_t *px,
                               uint8_t *py) {
  uint8_t x,y,n=0,i;
  uint16_t total=0, sectors=0, bit;
  if (width < 1u || height < 1u) return 0;
  for(y=0;y<height;++y) for(x=0;x<width;++x)
    if(cells[(uint16_t)y*width+x]=='f') ++total;

  if(total<=FOOD_PATCH_LIMIT) {
    for(y=0;y<height;++y) for(x=0;x<width;++x)
      if(cells[(uint16_t)y*width+x]=='f') {
        px[n]=x; py[n]=y; ++n;
      }
    return n;
  }
  /* One candidate per world sector, preserving the 4x4 atlas and
     respecting non-square maps (32x96, 96x32, etc.). */
  for(y=0;y<height;++y) for(x=0;x<width;++x)
    if(cells[(uint16_t)y*width+x]=='f') {
      uint8_t sector=(uint8_t)(((uint16_t)y*4u/height)*4u+
                                ((uint16_t)x*4u/width));
      bit=(uint16_t)(1u<<sector);
      if(!(sectors&bit)) {
        sectors|=bit; px[n]=x; py[n]=y;
        if(++n==FOOD_PATCH_LIMIT) return n;
      }
    }
  /* Fill still-open slots, excluding the already selected coordinates.
     This also handles worlds whose berries occupy only one sector. */
  for(y=0;y<height;++y) for(x=0;x<width;++x)
    if(cells[(uint16_t)y*width+x]=='f') {
      for(i=0;i<n;++i) if(px[i]==x && py[i]==y) break;
      if(i==n) {
        px[n]=x; py[n]=y;
        if(++n==FOOD_PATCH_LIMIT) return n;
      }
    }
  return n;
}
"""
cases = r"""
int main(void){
 static char world[255u*255u]; uint8_t a[16],b[16],c[16],d[16];
 unsigned n=0;
 for(unsigned w=1;w<=255;w+=7)for(unsigned h=1;h<=255;h+=13)for(unsigned k=0;k<12;k++){
  memset(world,'g',w*h);unsigned limit=k<5?k*4:k==5?17:k==6?w*h:0;
  for(unsigned i=0;i<limit;i++)world[rng()%(w*h)]='f';
  if(k>6)for(unsigned i=0;i<w*h;i++)if(rng()%((k-6)*13u)==0)world[i]='f';
  memset(a,0xa5,16);memset(b,0xa5,16);memset(c,0xa5,16);memset(d,0xa5,16);
  unsigned old=previous(world,w,h,a,b);visits=0;unsigned cur=food_patch_pick(world,w,h,c,d);
  assert(old==cur);assert(!memcmp(a,c,16));assert(!memcmp(b,d,16));++n;
 }
 memset(c,0xa5,16);memset(d,0xa5,16);visits=0;
 assert(!food_patch_pick(world,0,96,c,d));assert(!food_patch_pick(world,96,0,c,d));
 assert(!visits);for(unsigned i=0;i<16;i++)assert(c[i]==0xa5&&d[i]==0xa5);
 memset(world,'g',96*96);world[96*95+95]='f';visits=0;
 assert(food_patch_pick(world,96,96,c,d)==1);printf("GBA sparse map cell reads: %lu\n",visits);assert(visits==9216);
 printf("GBA exact selected coordinates and untouched output slots: %u maps\n",n);
 return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    source_file = Path(tmp) / "worldgen.c"
    exe = Path(tmp) / "worldgen"
    source_file.write_text(preamble + reference + actual + "\n" + cases)
    subprocess.run(shlex.split(os.environ.get("HOSTCC", "cc")) +
                   ["-std=c99", "-Wall", "-Wextra", "-Werror", "-pedantic", "-O2",
                    str(source_file), "-o", str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
