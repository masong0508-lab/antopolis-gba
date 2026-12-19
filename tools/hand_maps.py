# Draws the hand-made maps as 32x32 text: w water, s sand, g grass, h hill, f food patch (grass), Y your nest, R red nest
import math
def new(c='g'): return [[c]*32 for _ in range(32)]
def rect(m,x0,y0,x1,y1,c):
    for y in range(max(0,y0),min(32,y1+1)):
        for x in range(max(0,x0),min(32,x1+1)): m[y][x]=c
def disc(m,cx,cy,r,c):
    for y in range(32):
        for x in range(32):
            if (x-cx)**2+(y-cy)**2<=r*r: m[y][x]=c
def ring(m,cx,cy,r0,r1,c):
    for y in range(32):
        for x in range(32):
            d=(x-cx)**2+(y-cy)**2
            if r0*r0<=d<=r1*r1: m[y][x]=c
maps=[]
# 1 THE MOAT: red queen on a hill fort inside a moat, one sand gate; you start in a quiet meadow
m=new()
disc(m,24,8,8,'s'); ring(m,24,8,6,8,'w'); disc(m,24,8,5,'h'); disc(m,24,8,2,'g')
rect(m,14,7,19,8,'s'); rect(m,20,7,20,8,'g')                    # the gate (west side): sand bridge, then a ramp in
for (x,y) in [(5,8),(10,14),(14,24),(26,25),(8,20),(20,18)]: m[y][x]='f'
disc(m,12,6,3,'h'); disc(m,27,22,3,'h'); disc(m,6,14,2,'w')
m[26][4]='Y'; m[8][24]='R'
maps.append(("THE MOAT","ONE GATE INTO THE RED FORT",m))
# 2 TWIN ISLES: two islands, one thin land bridge in the middle, a berry island between
m=new('w')
disc(m,8,23,10,'s'); disc(m,8,23,8,'g'); disc(m,23,8,10,'s'); disc(m,23,8,8,'g')
disc(m,6,26,2,'h'); disc(m,25,5,2,'h')
for i in range(12,20): m[31-i][i]='s'; m[31-i][i+1]='s'               # narrow diagonal bridge
disc(m,26,26,3,'s'); disc(m,26,26,2,'g'); m[26][26]='f'                # a lonely island: build your own bridge
for (x,y) in [(10,18),(4,20),(21,12),(27,11),(15,16)]: m[y][x]='f'
m[26][4]='Y'; m[5][27]='R'
maps.append(("TWIN ISLES","ONE THIN BRIDGE",m))
# 3 THE MAZE: high walls (hill) between low sand paths, cliffs everywhere, a few ramps of grass
m=new('h')
for y in range(1,31,4): rect(m,1,y,30,y+1,'s')
for x in range(1,31,6): rect(m,x,1,x+1,30,'s')
for (x0,y0,x1,y1) in [(4,3,6,4),(12,7,14,8),(20,11,22,12),(8,15,10,16),(16,19,18,20),(24,23,26,24),(2,27,4,28),(26,3,28,4)]: rect(m,x0,y0,x1,y1,'h')
for (x,y) in [(9,5),(15,13),(21,21),(27,9),(3,17)]: m[y][x]='f'
for (x,y) in [(5,10),(11,22),(23,6),(17,27)]: m[y][x]='g'                   # little ramps up the walls
m[26][4]='Y'; m[5][27]='R'
maps.append(("THE MAZE","STAY ON THE PATHS",m))
# 4 HOURGLASS: two wide halves joined by a narrow grass waist; most berries sit in the waist
m=new('g')
for y in range(32):
    for x in range(32):
        d=abs((x-y))                                  # distance from the bottom-left/top-right diagonal
        if abs(x+y-31)>=3+d//2: m[y][x]='w'   # two lakes pinch the waist
for y in range(32):
    for x in range(32):
        if m[y][x]=='g' and any(0<=x+dx<32 and 0<=y+dy<32 and m[y+dy][x+dx]=='w' for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))): m[y][x]='s'
disc(m,5,5,3,'h'); disc(m,26,26,3,'h')
for (x,y) in [(15,16),(16,15),(13,18),(18,13),(8,22),(23,9)]: m[y][x]='f'
m[26][4]='Y'; m[5][27]='R'
maps.append(("HOURGLASS","MEET IN THE MIDDLE",m))
# 5 THE SPIRAL: the red queen sits on a high hill ringed by cliffs; ramps wind around to reach her
m=new('g')
disc(m,20,12,11,'s'); disc(m,20,12,9,'h'); disc(m,20,12,7,'s'); disc(m,20,12,5,'h'); disc(m,20,12,3,'s'); disc(m,20,12,2,'h')
for (x,y) in [(9,12),(10,12)]: m[y][x]='g'               # west ramp: meadow -> outer hill ring
for (x,y) in [(20,4),(20,5)]: m[y][x]='g'                 # north ramp: outer hill ring -> sand -> middle hill
for (x,y) in [(25,12),(26,12)]: m[y][x]='g'               # east ramp: middle hill -> sand -> inner hill
for (x,y) in [(20,14),(20,15)]: m[y][x]='g'               # south ramp: inner hill -> the summit
for (x,y) in [(5,8),(7,20),(14,26),(26,27),(29,23),(20,8)]: m[y][x]='f'
disc(m,6,14,2,'w')
m[26][4]='Y'; m[12][20]='R'
maps.append(("THE SPIRAL","CLIMB TO THE RED QUEEN",m))
# 6 POND HOP: a wide pond with a chain of little berry islands joined by sand causeways
m=new('w')
rect(m,0,22,9,31,'g'); rect(m,0,21,10,31,'s'); rect(m,0,22,9,31,'g')       # your shore (bottom left)
rect(m,22,0,31,10,'s'); rect(m,23,0,31,9,'g')                               # red shore (top right)
stones=[(8,17),(13,19),(14,13),(19,15),(18,9),(23,12)]
for (x,y) in stones: disc(m,x,y,2,'s'); m[y][x]='f'
chain=[(6,22)]+stones+[(24,9)]
for (x0,y0),(x1,y1) in zip(chain,chain[1:]):
    for x in range(min(x0,x1),max(x0,x1)+1):
        if m[y0][x]=='w': m[y0][x]='s'
    for y in range(min(y0,y1),max(y0,y1)+1):
        if m[y][x1]=='w': m[y][x1]='s'
disc(m,27,26,2,'s'); m[26][27]='f'                                          # a lonely stone: fill your own way across
disc(m,3,27,2,'h'); disc(m,28,3,2,'h')
m[26][4]='Y'; m[5][27]='R'
maps.append(("POND HOP","STEPPING STONES TO THE RED",m))
import sys
out=open(sys.argv[1] if len(sys.argv)>1 else 'src/maps.h','w')
out.write('''// HAND-MADE MAPS. Each map: name, description, width, height (32..96), then its rows of letters:
//   w water   s sand   g grass   h hill   f grass with a berry patch   Y your nest   R red nest
// Paste new maps from the MAP MAKER app at the end of the list (just before the closing "};") and they appear on the title screen.
#pragma once
typedef struct { const char *name, *desc; u8 w, h; const char *cells; } HandMap;   // cells: w*h letters, row by row
static const HandMap HMAPS[] = {
''')
for n,d,mm in maps:
    out.write('  {"%s", "%s", %d, %d,\n'%(n,d,len(mm[0]),len(mm)))
    for r in mm: out.write('    "%s"\n'%''.join(r))
    out.write('  },\n')
out.write('''};
#define NHAND ((u8)(sizeof(HMAPS) / sizeof(HMAPS[0])))
// The first three maps keep their old menu numbers (4..6) so INFINITE stays 7
// and MY MAP 8 for missions, link games and saves; newer maps follow at 9+.
#define NHAND0 3
''')
out.close()
for n,d,mm in maps:
    print(n); print('\n'.join(''.join(r) for r in mm[:6]))
