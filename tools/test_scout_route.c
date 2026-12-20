#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include "scout_route.h"

#define STRIDE 128
static uint8_t land[96][STRIDE], qx[96*96], qy[96*96];
static uint16_t distance[96][STRIDE];
static unsigned rand_state = 9917;

static unsigned next_rand(void) {
    rand_state = rand_state * 1664525u + 1013904223u;
    return rand_state >> 24;
}

static unsigned reference_bfs(unsigned w, unsigned h) {
    unsigned x,y,head=0,tail=1;
    for (y=0;y<h;y++) for (x=0;x<w;x++) distance[y][x]=65535;
    qx[0]=qy[0]=0; distance[0][0]=0;
    while (head<tail) {
        static const int dx[]={0,-1,0,1}, dy[]={-1,0,1,0};
        unsigned k;
        int sx=qx[head], sy=qy[head++];
        for(k=0;k<4;k++){
            int nx=sx+dx[k], ny=sy+dy[k], delta;
            if(nx<0||ny<0||nx>=(int)w||ny>=(int)h || !land[ny][nx] || distance[ny][nx]!=65535) continue;
            delta=land[ny][nx]-land[sy][sx];
            if(delta<-1||delta>1) continue;
            qx[tail]=(uint8_t)nx; qy[tail++]=(uint8_t)ny;
            distance[ny][nx]=(uint16_t)(distance[sy][sx]+1);
        }
    }
    return tail;
}

int main(void) {
    unsigned sample, reached=0, blocked=0, steps=0;
    for(sample=0;sample<180;sample++){
        unsigned x,y,w=32+8*(sample%9),h=32+8*((sample/9)%9),n,target;
        for(y=0;y<h;y++)for(x=0;x<w;x++) {
            unsigned k=next_rand(), rich=sample&1;
            land[y][x]=(uint8_t)(rich ? (k>=30 ? 2 : 0) : (k&3));
        }
        land[0][0]=2;
        n=reference_bfs(w,h);
        for(target=0;target<8;target++){
            uint8_t rx,ry,tx,ty;
            uint16_t dist;
            unsigned choice=(next_rand()*53u)%n;
            if(target<6){rx=qx[choice];ry=qy[choice];}
            else {rx=(uint8_t)(next_rand()%w);ry=(uint8_t)(next_rand()%h);}
            dist=distance[ry][rx];
            if(dist==65535){assert(!scout_route_prev(
                &land[0][0],&distance[0][0],STRIDE,w,h,rx,ry,&tx,&ty));blocked++;continue;}
            reached++;
            while(dist){
                assert(scout_route_prev(&land[0][0],&distance[0][0],STRIDE,w,h,rx,ry,&tx,&ty));
                assert(tx<w&&ty<h&&land[ty][tx] && distance[ty][tx]==--dist);
                assert((tx==rx && (ty+1==ry || ry+1==ty)) || (ty==ry && (tx+1==rx || rx+1==tx)));
                assert(land[ty][tx] + 1 >= land[ry][rx] && land[ry][rx] + 1 >= land[ty][tx]);
                rx=tx;ry=ty;steps++;
            }
            assert(rx==0 && ry==0);
        }
    }
    {
        /* 48 one-cell corridors, with alternating end bridges. This tests
           much more than Manhattan range and all four-digit labels. */
        unsigned x,y,n,d;
        uint8_t rx=0,ry=94,tx,ty;
        for(y=0;y<96;y++)for(x=0;x<96;x++)
            land[y][x]=(uint8_t)((!(y&1) || x==((y&2) ? 0u : 95u)) ? 2 : 0);
        n=reference_bfs(96,96);
        d=distance[94][0];
        assert(n==4656 && d==4654);
        while(d) {
            assert(scout_route_prev(&land[0][0],&distance[0][0],STRIDE,96,96,rx,ry,&tx,&ty));
            assert(distance[ty][tx] == --d);
            rx=tx;ry=ty;
        }
        assert(rx==0 && ry==0);
        printf("Scout route: 4,654-step maze chain and four-digit distance checked\n");
    }
    land[0][0]=3;land[0][1]=1;distance[0][0]=0;distance[0][1]=1;
    assert(!scout_route_prev(&land[0][0],&distance[0][0],STRIDE,2,1,1,0,&qx[0],&qy[0]));
    land[0][1]=0;
    assert(!scout_route_prev(&land[0][0],&distance[0][0],STRIDE,2,1,1,0,&qx[0],&qy[0]));
    assert(!scout_route_prev(&land[0][0],&distance[0][0],STRIDE,2,1,2,0,&qx[0],&qy[0]));
    assert(reached>1000 && blocked>100 && steps>5000);
    printf("Scout route: %u reachable, %u blocked, %u exact descent steps vs independent BFS\n",reached,blocked,steps);
    return 0;
}
