
/* Included after production code by test_army_routes.py. */
static void world_reset(u8 w,u8 h) {
    mw=w; mh=h;
    emp_setup_common();
    memset(hgt,0,sizeof hgt);
    memset(ea,0,sizeof ea);
    memset(ebl,0,sizeof ebl);
    memset(ralive,0,sizeof ralive);
    memset(pst,0,sizeof pst);
    memset(dbuf,255,sizeof dbuf);
    memset(fx,0,sizeof fx);
    nestx[0]=nesty[0]=nestx[1]=nesty[1]=1;
    gt=0; gw=gs=gm=0; ecity=enriv=0; rd=100;
    denials=alarms=expansions=buildings=slots=hostile_checks=fxn=0;
    pdirty=bj_again=0; bj_t=255; msg=""; rs=12345;
}
static void army_at(u8 i,u8 x,u8 y,u8 order) {
    ea[i]=(EA){.x=x,.y=y,.w=50,.foe=255,.alive=1,.ord=order};
}
static void order_tile(u8 i,u8 x,u8 y) {
    etgt=1; etgt_a=i; cx=x; cy=y; march_to_cursor();
}
static void click_order(u8 i,u8 down) {
    static const u16 keys[]={J_DOWN,J_DOWN,J_A};
    assert(down<=2);
    cx=ea[i].x; cy=ea[i].y; test_keys=keys+2-down; key_count=1+down;
    panel_open(); assert(!key_count);
}
static void ticks(unsigned n) {
    while (n--) { armies_tick(); gt++; }
}
static void refused_tile(int isolated) {
    static u16 prev_field[MAXH][MAXW];
    EA prev[EAN];
    for (int mode=0;mode<2;mode++) for (u8 p=0;p<2;p++) {
        world_reset(9,7);
        for (u8 x=1;x<=3;x++) hgt[3][x]=1;
        hgt[3][5]=1;
        army_at(0,1,3,0); army_at(1,2,3,0);
        order_tile(1,3,3);
        memcpy(prev_field,efld,sizeof efld); memcpy(prev,ea,sizeof ea);
        etgt=1; etgt_a=0; cx=isolated?5:4; cy=3; ps_save(p);
        ps_load(1-p); assert(!etgt); ps_save(1-p); ps_load(p);
        if (mode) city_input(p,J_A); else emp_input(p,J_A);
        assert(!strcmp(msg,isolated ? "NO ROUTE TO THAT TILE" : "CHOOSE DRY GROUND"));
        assert(etgt && etgt_a==0 && denials==1 && alarms==1);
        assert(!memcmp(ea,prev,sizeof ea) && !memcmp(efld,prev_field,sizeof efld));
        /* The existing march belongs to slot 1, which first moves at gt=1. */
        ticks(1); assert(ea[1].x==2 && ea[1].y==3);
        ticks(1); assert(ea[1].x==3 && ea[1].y==3);
        ps_save(p); ps_load(1-p); assert(!etgt); ps_load(p);
        cx=1; /* origin equals target, still a valid shared redirection */
        if (mode) {city_input(p,0); city_input(p,J_A);} else {emp_input(p,0); emp_input(p,J_A);}
        assert(!etgt && ea[0].ord==1 && ea[1].ord==1 && efld[3][1]==0 && alarms==2);
        ticks(6); assert(ea[0].x==1 && ea[1].x==1);
    }
}
static void rivals(void) {
    world_reset(9,7);
    for (int y=1;y<6;y++) for (int x=1;x<=3;x++) hgt[y][x]=1;
    hgt[2][5]=1;
    army_at(0,3,2,0); army_at(1,2,2,0); order_tile(1,1,5);
    enriv=2; ralive[0]=ralive[1]=1;
    rx[0]=5; ry[0]=2; rx[1]=1; ry[1]=5;
    click_order(0,1);
    assert(!strcmp(msg,"TO WAR!") && efld[5][1]==0 && ea[0].ord==3 && ea[1].ord==3);
    static u16 prev_field[MAXH][MAXW]; EA prev[EAN];
    memcpy(prev_field,efld,sizeof efld); memcpy(prev,ea,sizeof ea);
    ralive[1]=0; click_order(0,1);
    assert(!strcmp(msg,"NO REACHABLE RIVAL") && denials==1 && alarms==2);
    assert(!memcmp(ea,prev,sizeof ea) && !memcmp(efld,prev_field,sizeof efld));
    ralive[0]=0; click_order(0,1); assert(!strcmp(msg,"NO RIVALS LEFT"));
    ralive[0]=ralive[1]=1;
    rx[0]=1; ry[0]=2; rx[1]=3; ry[1]=4;
    click_order(0,1); assert(efld[2][1]==0);
    /* Existing siege triggers across an adjacent cliff, even on Hold. */
    rx[0]=4; ry[0]=2; rhp[0]=5; hgt[2][4]=4; ea[0].ord=0; ticks(1);
    assert(rhp[0]==3);
}
static void shores(void) {
    for (int k=0;k<4;k++) {
        world_reset(9,7); army_at(0,4,3,0);
        u8 x=4+DX[k], y=3+DY[k]; hgt[y][x]=1;
        order_tile(0,x,y); ticks(1); assert(ea[0].x==x && ea[0].y==y);
    }
    world_reset(9,7); army_at(0,4,3,0);
    /* East is expanded first but the closer living rival is to the west. */
    hgt[3][5]=hgt[3][6]=hgt[3][7]=1; hgt[3][2]=hgt[3][3]=1;
    enriv=2; ralive[0]=ralive[1]=1; rx[0]=7; rx[1]=2; ry[0]=ry[1]=3;
    click_order(0,1); assert(efld[3][2]==0 && ea[0].ord==3);
    ticks(1); assert(ea[0].x==3);
}
static void home(void) {
    world_reset(9,7); hgt[1][1]=hgt[3][5]=1; army_at(0,5,3,1);
    bfs(0); bfs_start(1);
    click_order(0,2); assert(!strcmp(msg,"HOME ROUTE BLOCKED") && ea[0].ord==1 && denials==1);
    draw_around(5,3);
    click_order(0,2); assert(!strcmp(msg,"GOING HOME") && ea[0].ord==2);
    ticks(2); assert(ea[0].ord==2);
    bfs_tick(99); bfs_tick(0); assert(bj_t==0);
    ticks(2); assert(ea[0].ord==2);
    bfs_tick(99); assert(bj_t==1 && !pdirty);
    ticks(2); assert(!ea[0].ord && !strcmp(msg,"HOME ROUTE BLOCKED"));
    msg="quiet"; ticks(4); assert(!strcmp(msg,"quiet"));
    hgt[1][2]=1; army_at(0,3,1,0); ea[0].s=3; ea[0].m=4;
    bfs(0); click_order(0,2); ticks(4);
    assert(!ea[0].alive && gw==50 && gs==3 && gm==4);
}
static void pending_adjacent_home(void) {
    world_reset(9,7); hgt[1][1]=hgt[1][2]=1;
    bfs(0); army_at(0,2,1,2); ea[0].s=3; ea[0].m=4;
    draw_around(7,5); ticks(1);
    assert(!ea[0].alive && gw==50 && gs==3 && gm==4);
    world_reset(9,7); hgt[1][1]=hgt[1][2]=1;
    bfs(0); army_at(0,2,1,2); hgt[1][2]=4; draw_around(2,1);
    ticks(1); assert(ea[0].alive && ea[0].ord==2 && !gw);
    bfs(0); pdirty=0; ticks(2);
    assert(!ea[0].ord && !strcmp(msg,"HOME ROUTE BLOCKED"));
}
static void dig(void) {
    world_reset(9,7);
    for (int y=1;y<6;y++) for (int x=1;x<8;x++)
        if (x!=4 || y==1 || y==3) hgt[y][x]=1;
    army_at(0,3,3,0); order_tile(0,6,3); assert(efld[3][3]==3);
    set_ter(3,4,1); assert(do_build(L_DIG,4,3)); expansions=0;
    ticks(1); assert(ea[0].ord==1 && efld[3][3]==7 && ea[0].y==2);
    printf("dig detour: %u expansions; distance 3 -> 7\n",expansions);
    ticks(18); assert(ea[0].x==6 && ea[0].y==3 && !ea[0].ord);
}
static void bridges(void) {
    world_reset(10,7); for (int x=1;x<=8;x++) hgt[3][x]=1;
    hgt[3][4]=0; army_at(2,1,3,0); army_at(4,6,3,0);
    order_tile(2,8,3); assert(etgt);
    assert(add_b(4,3,B_BRIDGE)); order_tile(2,8,3); order_tile(4,8,3);
    army_at(0,4,2,0); ea[0].team=1; ebl[0].hp=1;
    ticks(1);
    assert(!hgt[3][4] && !ea[2].ord && ea[2].x==1 && !strcmp(msg,"ARMY ROUTE BLOCKED"));
    assert(ea[4].ord==1 && ea[4].x==7);
}
static void flooded_goal(void) {
    world_reset(9,7); memset(hgt,1,sizeof hgt); army_at(0,1,1,0);
    order_tile(0,6,4); city_flood_power(6,4); ticks(1);
    assert(!ea[0].ord && !strcmp(msg,"ARMY ROUTE BLOCKED") && ea[0].x==1);
}
static void distance(void) {
    world_reset(128,96);
    for (int y=0;y<95;y+=2) {
        memset(hgt[y],1,128);
        hgt[y+1][y%4==0 ? 127 : 0]=1;
    }
    army_at(0,0,0,0); order_tile(0,0,94);
    assert(ea[0].ord==1 && efld[0][0]==48*127+94);
    ticks(1); assert(ea[0].x==1 && ea[0].y==0);
}
static void interrupted(void) {
    static u16 saved_queue[MAXW*MAXH], saved_field[MAXH][MAXW], saved_work[MAXH][MAXW];
    for (u8 team=0;team<2;team++) {
        world_reset(128,96); memset(hgt,1,sizeof hgt);
        hgt[4][4]=4; /* solitary cliff */
        army_at(0,1,1,0); order_tile(0,127,95);
        bfs_start(team); bfs_run(15);
        u16 hd=bj_hd, tl=bj_tl;
        u16 (*active)[MAXW]=bj_d;
        memcpy(saved_queue,bq,sizeof bq); memcpy(saved_work,active,sizeof saved_work);
        memcpy(saved_field,efld,sizeof efld);
        order_tile(0,4,4);
        assert(etgt && !strcmp(msg,"NO ROUTE TO THAT TILE"));
        assert(!memcmp(saved_field,efld,sizeof efld) && ea[0].ord==1);
        order_tile(0,127,0); assert(!etgt && efld[95][0]==222 && efld[4][4]==NOPATH);
        assert(bj_t==team && bj_hd==hd && bj_tl==tl && active==bj_d);
        assert(!memcmp(saved_queue,bq,sizeof bq) && !memcmp(saved_work,active,sizeof saved_work));
        bfs_tick(65535); assert(dnp[team][95][127]==220);
    }
}
static void reset_cache(void) {
    world_reset(9,7); memset(hgt,1,sizeof hgt);
    army_at(0,1,1,0); order_tile(0,5,1); assert(ea[0].ord==1);
    world_reset(9,7); hgt[1][1]=hgt[1][5]=1;
    army_at(0,1,1,0); order_tile(0,5,1);
    assert(etgt && !strcmp(msg,"NO ROUTE TO THAT TILE") && !ea[0].ord);
}
static void empty_flood(void) {
    world_reset(9,7); hgt[1][1]=hgt[1][2]=1;
    army_at(0,1,1,0); order_tile(0,2,1); expansions=0;
    city_flood_power(7,5); order_tile(0,2,1); assert(!expansions && ea[0].ord==1);
}
static void reuse(void) {
    world_reset(96,96); memset(hgt,1,sizeof hgt); hgt[47][47]=0;
    army_at(0,46,47,0); army_at(1,48,47,0);
    order_tile(0,47,47); assert(expansions==0);
    order_tile(0,70,70); assert(expansions==9215); expansions=0;
    memset(&gen_scratch,165,sizeof gen_scratch);
    order_tile(1,70,70); assert(expansions==0 && ea[1].ord==1);
    hgt[12][12]=0; draw_around(12,12); order_tile(0,70,70);
    assert(expansions==9214 && efld[12][12]==NOPATH);
    expansions=0;
    for (u8 x=10;x<13;x++) { hgt[11][x]=0; draw_around(x,11); }
    assert(!expansions); ticks(4); assert(expansions==9211);
    puts("96x96 expansions: water 0; first goal 9215; repeat 0; edit 9214; three edits 9211");
}
static void defense(int count) {
    world_reset(40,32); nbl=160;
    for (u8 i=0;i<nbl;i++) ebl[i]=(EB){.x=7,.y=7,.t=i<40?B_TOWER:B_BARR,.staff=1};
    if (!count) {
        ticks(4); printf("peace: %u gate checks, %u buildings, %u target slots, %u effects, RNG %lu\n",
                         hostile_checks,buildings,slots,fxn,(unsigned long)rs);
        assert(hostile_checks==56 && !buildings && !slots && !fxn && rs==12345); return;
    }
    /* No path to home. Slot 0 survives movement with just one warrior.
       The first tower reduces it to zero. Every later tower still targets it. */
    for (int i=0;i<count;i++) {army_at(i,7+i,7,0); ea[i].team=1;}
    ea[0].w=1; ticks(1);
    assert(buildings==160 && slots==20 && fxn==20 && rs==12345);
    assert(!ea[0].w && ea[0].alive && (count==1 || ea[1].w==50));
    for (int i=0;i<8;i++) assert(fx[i].tile==FX_SPLASH && fx[i].x==56 && fx[i].y==56);
    /* On the next tick slot 0 is retired; only slot 1 can draw fire. */
    ticks(1); assert(!ea[0].alive && rs==12345);
    assert(count==1 ? fxn==20 : ea[1].w==30 && fxn==40);
    printf("%d hostile(s), two ticks: warriors %u/%u, effects %u, RNG %lu\n",
           count,ea[0].w,ea[1].w,fxn,(unsigned long)rs);
}
static void zero_after_garrison(void) {
    world_reset(9,7); nbl=1;
    ebl[0]=(EB){.x=2,.y=1,.t=B_TOWER,.staff=1};
    army_at(0,1,1,0); ea[0].team=1; ea[0].w=1; gw=15;
    hgt[1][1]=1; bfs(0); ticks(1);
    /* Garrison damage leaves this hostile alive with zero strength before
       the defense gate. The tower still produces its original hit effect. */
    assert(ea[0].alive && !ea[0].w && gw==14 && fxn==2 && slots==1);
    assert(fx[0].tile==FX_PUFF && fx[1].tile==FX_SPLASH && rs==12345);
    puts("live zero after garrison: 14 guards, tower splash on slot 0, RNG 12345");
}
int main(int argc,char **argv) {
    setvbuf(stdout,NULL,_IONBF,0);
    assert(argc==2);
    const char *s=argv[1];
    if (!strcmp(s,"water")) refused_tile(0);
    else if (!strcmp(s,"isolated")) refused_tile(1);
    else if (!strcmp(s,"rivals")) rivals();
    else if (!strcmp(s,"home")) home();
    else if (!strcmp(s,"adjacent-home")) pending_adjacent_home();
    else if (!strcmp(s,"shores")) shores();
    else if (!strcmp(s,"dig")) dig();
    else if (!strcmp(s,"bridges")) bridges();
    else if (!strcmp(s,"flood")) flooded_goal();
    else if (!strcmp(s,"distance")) distance();
    else if (!strcmp(s,"reuse")) reuse();
    else if (!strcmp(s,"peace")) defense(0);
    else if (!strcmp(s,"interrupted")) interrupted();
    else if (!strcmp(s,"reset")) reset_cache();
    else if (!strcmp(s,"empty-flood")) empty_flood();
    else if (!strcmp(s,"defense")) {defense(1); defense(2); zero_after_garrison();}
    else return 2;
    puts(s); return 0;
}
