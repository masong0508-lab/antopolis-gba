#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include "scout_crossing.h"
#include "scout_route.h"

#define S 12
static uint8_t ground[S*S];
static uint16_t p1[S*S],p2[S*S],candidate[S*S];
static unsigned rng=10523;
static unsigned pick(void) { rng=rng*1664525u+1013904223u; return rng>>24; }
static void flood(uint16_t *distance, unsigned origin, unsigned w, unsigned h) {
    unsigned i, queue[S*S], head=0, tail=1;
    for (i=0;i<S*S;i++) distance[i]=UINT16_MAX;
    distance[origin]=0;queue[0]=origin;
    while(head<tail) {
        unsigned v=queue[head++], x=v%S,y=v/S;
        const int nx[]={ (int)x-1,(int)x+1,(int)x,(int)x };
        const int ny[]={ (int)y,(int)y,(int)y-1,(int)y+1 };
        for (i=0;i<4;i++) {
            unsigned q;
            int diff;
            if(nx[i]<0||ny[i]<0||(unsigned)nx[i]>=w||(unsigned)ny[i]>=h)continue;
            q=(unsigned)ny[i]*S+(unsigned)nx[i];
            if(distance[q]!=UINT16_MAX||!ground[q])continue;
            diff=(int)ground[v]-(int)ground[q];
            if(diff<-1||diff>1)continue;
            distance[q]=(uint16_t)(distance[v]+1);
            queue[tail++]=q;
        }
    }
}

static unsigned checked, repairs, impossibles;
static void compare(unsigned w,unsigned h,unsigned home,unsigned red) {
    ScoutCrossing actual={0}, expect={0};
    unsigned x,y,height,cost, best=4;
    flood(p1,home,w,h);
    flood(p2,red,w,h);
    if(p1[red]!=UINT16_MAX) return;
    for(y=0;y<h;y++)for(x=0;x<w;x++){
        unsigned at=y*S+x, old=ground[at];
        if(at==home||at==red)continue;
        for(height=1;height<=3;height++){
            if(height==old)continue;
            ground[at]=(uint8_t)height;
            cost=height>old?height-old:old-height;
            flood(candidate,home,w,h);
            if(candidate[red]!=UINT16_MAX && (cost<best || (cost==best && candidate[red]<expect.steps))) {
                expect=(ScoutCrossing){(uint8_t)x,(uint8_t)y,(uint8_t)height,candidate[red]};
                best=cost;
            }
        }
        ground[at]=(uint8_t)old;
    }
    assert(scout_crossing(ground,p1,p2,S,w,h,&actual)==(best<4));
    if(best<4){
        assert(actual.x==expect.x&&actual.y==expect.y&&actual.height==expect.height&&actual.steps==expect.steps);
        unsigned team, total=0;
        const uint16_t *fields[]={p1,p2};
        const unsigned nests[]={home,red};
        for(team=0;team<2;team++) {
            uint8_t nx,ny,x0,y0;
            unsigned at;
            assert(scout_crossing_arm(ground,fields[team],S,w,h,&actual,&nx,&ny));
            assert((nx==actual.x&&(ny+1==actual.y||ny==actual.y+1))||
                   (ny==actual.y&&(nx+1==actual.x||nx==actual.x+1)));
            at=ny*S+nx;
            assert(ground[at] && ground[at]+1>=actual.height && actual.height+1>=ground[at]);
            total+=fields[team][at]+1;
            while(fields[team][ny*S+nx]){
                assert(nx!=actual.x||ny!=actual.y);
                assert(scout_route_prev(ground,fields[team],S,w,h,nx,ny,&x0,&y0));
                assert(fields[team][ny*S+nx]==fields[team][y0*S+x0]+1);
                nx=x0; ny=y0;
            }
            assert((unsigned)ny*S+nx==nests[team]);
        }
        assert(total==expect.steps);
        repairs++;
    }else impossibles++;
    checked++;
}

int main(void) {
    unsigned sample;
    for(sample=0;sample<1200;sample++){
        unsigned w=4+sample%9,h=4+(sample/9)%9,x,y, home=0, red=(h-1)*S+w-1;
        for(y=0;y<h;y++)for(x=0;x<w;x++) ground[y*S+x]=(uint8_t)(pick()&3);
        ground[home]=2;ground[red]=2;
        compare(w,h,home,red);
    }
    for(sample=0;sample<16384;sample++){
        unsigned x,y,bits=sample;
        for(y=0;y<3;y++)for(x=0;x<3;x++){
            if((!x&&!y)||(x==2&&y==2)) ground[y*S+x]=2;
            else { ground[y*S+x]=(uint8_t)(bits&3); bits>>=2; }
        }
        compare(3,3,0,2*S+2);
    }
    assert(checked>350&&repairs>100&&impossibles>100);
    printf("Blueprint crossings: %u disconnected boards, %u exhaustive one-cell fixes, %u impossible against brute-force BFS\n",checked,repairs,impossibles);
    return 0;
}
