/* Compiled with the live panel by test_army_dispatch.py. Input and the tile
   display replace hardware; formation, selection, costs and orders run live. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef uint8_t u8;
typedef uint16_t u16;
typedef int32_t s32;
enum { EAN=14, B_NEST=1, B_BARR, B_SPIT, T_SHELL, B_WONDER, B_GUARD, ORN,
       J_B=32, J_A=16, J_DOWN=8, J_UP=4, J_START=128, J_L=256, J_R=512 };
typedef struct { u8 x,y,ox,oy,age,team,alive,ord,fl,foe; u16 w,s,m,peak; } EA;
typedef struct { u8 x,y,t,hp,staff; } EB;
static EA ea[EAN]; static EB ebl[4];
static struct { const char *nm,*d1,*d2; u8 jobs,f,d,a; } BD[16];
static u8 ebi[32][32],cx=6,cy=8,nestx[2]={6,26},nesty[2]={8,23},
 nb_of[16],etgt,etgt_a,enriv,rx[3],ry[3],ralive[3],ecity,eplace,shell;
static u16 emp_,gw=20,gs,gm,wprog,rf,rd,ra,BGMAP1[640]; static s32 cash;
static char screen[20][31];
static const u16 *keys;
static unsigned remaining, denial_sounds;
typedef int8_t s8;
typedef int16_t s16;
#define MAXW 128
#define MAXH 96
#define W 32
#define H 32
#define NOPATH UINT16_MAX
static const s8 DX[]={1,-1,0,0}, DY[]={0,0,1,-1};
static u8 hgt[MAXH][MAXW], pdirty, bj_t=255;
static u16 efld[MAXH][MAXW], dnp[2][MAXH][MAXW];
static const char *message;
#define has_t(t) (shell)
#define hide_all() ((void)0)
#define vsync() ((void)0)
#define oam_flush() ((void)0)
#define ewait_clear() ((void)0)
#define ov_fill(...) memset(screen, ' ', sizeof screen)
#define ui_full() ((void)0)
#define big(y,t) ps(0,y,t,0)
#define pm_rule(...) ((void)0)
#define say(t) (message=(t))
#define dist(a,b) abs((a)-(b))
#define sfx_alarm() ((void)0)
#define sfx_deny() (++denial_sounds)
#define sfx_spawn() ((void)0)
#define city_build_menu() 7
#define build_menu() 6
#define del_b(i) (ebi[cy][cx]=0)
#define terr_calc() ((void)0)
#define eredraw(...) ((void)0)
#define radd(p,v) (*(p)+=(v))
#define ov_clear() ((void)0)
static int ekey(void) { assert(remaining); --remaining; emp_ = *keys++; return 1; }
static void ps(int x,int y,const char *s,int pal) {
    (void)pal;
    assert(x >= 0 && y >= 0 && y < 20 && x + strlen(s) <= 30);
    memcpy(&screen[y][x],s,strlen(s));
}
static void pc(int x,int y,char c,int pal) { char s[] = {c, 0}; ps(x,y,s,pal); }
static void pn(int x,int y,unsigned v,int pal) { char s[3]; snprintf(s,sizeof s,"%2u",v%100); ps(x,y,s,pal); }
static void p3(int x,int y,unsigned v,int pal) { char s[4]; snprintf(s,sizeof s,"%3u",v%1000); ps(x,y,s,pal); }

/* PRODUCTION */

#define OPEN(...) do { const u16 k[] = {__VA_ARGS__}; keys = k; remaining = sizeof k/sizeof *k; panel_open(); } while(0)
static void row(int y,const char *s) {
    if (memcmp(&screen[y][3],s,strlen(s))) {
        fprintf(stderr, "row %d: expected '%s', displayed '%.27s'\n", y, s, &screen[y][3]);
        exit(1);
    }
}

/* One player leaves March pending; the other forms a replacement at the nest. */
static void check_replacement(u8 owner, void (*target)(u16)) {
    u8 other = 1 - owner;
    memset(ea, 0, sizeof ea);
    memset(pst, 0, sizeof pst);
    pst[0].x = pst[1].x = 6;
    pst[0].y = pst[1].y = 8;
    ebi[8][6] = 1; ebl[0].t = B_NEST;
    gw = 20; gs = gm = 0;
    ps_load(owner);
    OPEN(J_A);
    OPEN(J_DOWN,J_DOWN,J_A,J_A);
    assert(etgt && etgt_a == 0 && ea[0].w == 20);
    ps_save(owner);
    assert(new_army(0, 10, 11, 5, 0, 0) == &ea[1]);
    ea[1].ord = 3;
    ea[0].alive = 0;
    ps_load(other);
    gw = 10;
    OPEN(J_A);
    ps_save(other);
    assert(ea[0].alive && ea[0].w == 10 && ea[0].ord == 0 && gw == 0);

    ps_load(owner);
    assert(etgt);
    cx = 18; cy = 20; route_x = 1; route_y = 2;
    denial_sounds = 0; message = 0;
    target(J_A);
    assert(!etgt && route_x == 1 && route_y == 2 && ea[0].ord == 0 && ea[1].ord == 3);
    assert(denial_sounds == 1 && message && !strcmp(message, "ARMY NO LONGER AVAILABLE"));

    /* A new selection of the replacement grants an ordinary March. */
    cx = 6; cy = 8;
    OPEN(J_DOWN,J_DOWN,J_A,J_A);
    assert(etgt && etgt_a == 0);
    cx = 18; cy = 20;
    target(J_A);
    assert(!etgt && route_x == 18 && route_y == 20 && ea[0].ord == 1 && ea[1].ord == 1);
}

static void check_allocation_cursors(void) {
    /* The simulation may allocate while the local player's live cursor is
       loaded. A later ps_save must never resurrect that stale selection. */
    memset(ea, 0, sizeof ea);
    pst[0].tgt = pst[1].tgt = 1;
    pst[0].tgta = pst[1].tgta = 0;
    ps_load(1);
    assert(new_army(0, 6, 8, 10, 0, 0) == &ea[0]);
    assert(etgt && etgt_a == EAN);
    ps_save(1);
    for (u8 p = 0; p < 2; p++) {
        ps_load(p);
        assert(etgt && etgt_a == EAN);
    }

    /* One cursor points to slot 0, the other to 1. Allocating slot 1
       leaves the unrelated, currently loaded slot 0 selection intact. */
    pst[0].tgta = 0; pst[1].tgta = 1;
    ps_load(0);
    assert(new_army(1, 6, 8, 5, 0, 0) == &ea[1]);
    ps_save(0);
    assert(pst[0].tgt && pst[0].tgta == 0 && pst[1].tgt && pst[1].tgta == EAN);

    for (u8 i = 0; i < EAN; i++) ea[i].alive = 1;
    pst[1].tgta = 1;
    ps_load(1);
    assert(!new_army(0, 6, 8, 10, 0, 0));
    assert(etgt && etgt_a == 1 && pst[0].tgt && pst[0].tgta == 0 && pst[1].tgt && pst[1].tgta == 1);
}

int main(void) {
    memset(hgt,1,sizeof hgt); army_route_changed();
    ebi[cy][cx]=1; ebl[0].t=B_NEST;
    BD[B_NEST].nm="NEST"; BD[B_NEST].d1=BD[B_NEST].d2="";
    BD[B_BARR].nm="BARRACKS"; BD[B_BARR].d1=BD[B_BARR].d2="";
    OPEN(J_A);
    assert(ea[0].alive && ea[0].x==6 && ea[0].y==8 && ea[0].ord==0);
    assert(!gw && !gs && !gm && ea[0].w==20 && !ea[0].s && !ea[0].m);
    OPEN(J_B);
    row(9,"FORM AN ARMY"); row(11,"OPEN THE BUILD MENU"); row(13,"ARMY ORDERS");
    OPEN(J_DOWN,J_DOWN,J_A,J_A);
    assert(etgt && etgt_a==0 && !gw && ea[0].w==20);
    etgt=0;
    OPEN(J_DOWN,J_DOWN,J_A,J_B,J_UP,J_A);
    assert(!remaining && eplace==6 && !etgt); /* Back returns to the orders row. */
    ecity=2; OPEN(J_DOWN,J_A); assert(eplace==7); ecity=0;
    ebi[cy][cx]=0;
    ea[1]=ea[2]=ea[4]=ea[7]=ea[12]=ea[0];
    ea[1].team=1; ea[4].alive=0; ea[7].x++;
    OPEN(J_B); assert(!remaining && !etgt);
    OPEN(J_R,J_B);
    assert(!memcmp(&screen[6][1], "L/R ARMY  2/ 3", 14));
    OPEN(J_R,J_A); assert(etgt && etgt_a==2); etgt=0;
    OPEN(J_R,J_R,J_A); assert(etgt && etgt_a==12); etgt=0;
    OPEN(J_R,J_R,J_R,J_A); assert(etgt && etgt_a==0); etgt=0;
    OPEN(J_L,J_A); assert(etgt && etgt_a==12); etgt=0;
    OPEN(J_R,J_DOWN,J_DOWN,J_A); assert(ea[2].ord==2 && ea[0].ord==0);
    OPEN(J_R,J_UP,J_A); assert(ea[2].ord==0);
    enriv=1; ralive[0]=1; rx[0]=16; ry[0]=8;
    OPEN(J_L,J_DOWN,J_A); assert(ea[12].ord==3 && ea[1].ord==0);

    ebi[cy][cx]=1; ebl[0].t=B_BARR; nb_of[B_SPIT]=shell=1;
    OPEN(J_B);
    row(9,"TRAIN 10 WARRIORS"); row(11,"TRAIN 10 SPITTERS");
    row(13,"TRAIN 5 MAJORS"); row(15,"DEMOLISH (HALF BACK)"); row(17,"ARMY ORDERS");
    rf=rd=ra=100;
    OPEN(J_A,J_B); OPEN(J_DOWN,J_A,J_B); OPEN(J_DOWN,J_DOWN,J_A,J_B);
    assert(gw==10 && gs==10 && gm==5 && rf==75 && rd==80 && ra==85);
    OPEN(J_UP,J_A,J_START); assert(!remaining && !etgt);
    OPEN(J_UP,J_A,J_L,J_A); assert(etgt && etgt_a==12); etgt=0;
    OPEN(J_UP,J_UP,J_A); assert(!ebi[cy][cx]);
    ea[0].alive=ea[2].alive=ea[12].alive=0;
    OPEN(J_A); assert(remaining==1 && !etgt);
    /* Both map modes resume simulation while a player is choosing a target.
       A dead slot, including one recycled for a rival, cannot redirect other armies. */
    void (*const target_inputs[])(u16) = {emp_input_target, city_input_target};
    for (unsigned mode=0; mode<2; mode++) {
        ea[0].alive=1; ea[0].team=0;
        for (int invalid=0; invalid<3; invalid++) {
            etgt=1; etgt_a=(invalid==2 ? EAN : 2);
            ea[0].ord=3; ea[2].alive=(invalid==1); ea[2].team=(invalid==1); ea[2].ord=0;
            route_x=18; route_y=20; message=0; denial_sounds=0;
            target_inputs[mode](J_A);
            assert(!etgt && route_x==18 && route_y==20);
            assert(ea[0].ord==3 && ea[2].ord==0);
            assert(message && strcmp(message,"ARMY NO LONGER AVAILABLE")==0);
            assert(denial_sounds==1);
        }
        etgt=1; etgt_a=2; ea[2].alive=1; ea[2].team=0;
        target_inputs[mode](J_B);
        assert(!etgt && route_x==18 && route_y==20 && ea[0].ord==3);
        etgt=1; target_inputs[mode](J_A);
        assert(!etgt && route_x==cx && route_y==cy && ea[2].ord==1 && ea[0].ord==1);
    }
    for (unsigned mode=0; mode<2; mode++) {
        for (u8 owner=0; owner<2; owner++) check_replacement(owner, target_inputs[mode]);
    }
    check_allocation_cursors();
    puts("Army allocation: both player directions and map modes reject stale March after friendly slot reuse");
    puts("Army panel: occupied nest dispatch, return/cancel, both build menus, stacked slots and barracks PASS");
}
