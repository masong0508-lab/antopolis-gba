#!/usr/bin/env python3
"""Exercise solo chase/orbit and return a berry using the real GBA cartridge."""
import argparse
import json
from collections import deque
import math
import pathlib
import struct
from linked_smoke import A, B, SELECT, START, LEFT, RIGHT, UP, DOWN, L, R
from test_editor_roundtrip import EditorEmulator
from test_eye_terrain import Symbols, ReadOnlyState, options_fixture, pilots

def run(rom, elf, core, out):
    e = EditorEmulator(rom, core, out)
    r = ReadOnlyState(e, Symbols(elf, rom))
    raw = rom.read_bytes()
    sin_at = r.symbols.items["SINT"][0] - 0x08000000
    sint = struct.unpack_from("<256h",raw,sin_at)
    def snap():
        s = r.capture()[0]
        w = r.world(s)
        assert w["eye_tab"] and w["display_mode"] == 1 and pilots(w)[0], "solo eye is not running"
        return s, w, pilots(w)[0]
    q95 = (516096 // (2*95-83))*4//3
    angles = {(((-q95*sint[a])>>16)&65535,((q95*sint[(a+64)&255])>>16)&65535):a
              for a in range(256)}
    def angle(s,w):
        ab,cd,_,_=row(s,w,95)
        return angles[ab&65535,cd&65535]
    def row(s,w,y):
        return struct.unpack("<4i",r.memory(s,w["eye_tab"]+16*y,16))
    def position(s,w):
        a = angle(s,w)
        cs,sn = sint[(a+64)&255],sint[a]
        k = 516096 // (2*95-83)
        q = k*4//3
        pa,pc=(-q*sn)>>16,(q*cs)>>16
        _,_,x,y = row(s,w,95)
        return ((x-((k*cs)>>8)+pa*120-(pa>>1))//8 + w["fox"]*256 + int(cs*5/2),
                (y-((k*sn)>>8)+pc*120-(pc>>1))//8 + w["foy"]*256 + int(sn*5/2))
    def key(k, count):
        e.keys=[set(k),set()]
        e.tick(count)
    def drive(target):
        for _ in range(124):
            s,w,p=snap()
            x,y=position(s,w)
            tx,ty = ((v*256+128) for v in target)
            dx,dy=tx-x,ty-y
            if abs(dx)<27 and abs(dy)<27:
                return
            wanted=round(math.atan2(dy,dx)*128/math.pi)&255
            diff=(wanted-angle(s,w)+128)%256-128
            if abs(diff)>8:
                key({RIGHT if diff>0 else LEFT},min(10,max(1,abs(diff)//5)))
            else:
                key({UP},min(7,max(1,(max(abs(dx),abs(dy))-12)//20)))
        raise AssertionError(("steering timeout",target,snap()[2],position(*snap()[:2])))
    def path(s,w,p,home=False):
        start=(p["x"],p["y"])
        nx,ny=w["nestx"][0],w["nesty"][0]
        q=deque([start]); visited={start:None}; target=None
        food=r.array(s,"food")
        while q:
            x,y=q.popleft()
            if ((max(abs(x-nx),abs(y-ny))<=1) if home else bool(food[y*128+x]) and max(abs(x-nx),abs(y-ny))>=3):
                target=(x,y); break
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                a,b=x+dx,y+dy
                if (a,b) in visited or not(0<a<w["mw"]-1 and 0<b<w["mh"]-1): continue
                if not w["hgt"][b*128+a] or abs(w["hgt"][b*128+a]-w["hgt"][y*128+x])>1: continue
                visited[a,b]=(x,y);q.append((a,b))
        assert target is not None, "No reachable food/home for test seed"
        result=[]
        while target!=start:
            result.append(target);target=visited[target]
        return result[::-1]
    try:
        e.tick(1);options_fixture(e)
        # Restore legacy options on port 2; set only the new independent camera preference there.
        import ctypes
        ptr,_=e.memory(1)
        ctypes.memmove(ptr+9342,b"VW\x01\xfe",4)
        e.tick(850)
        e.press(A,released=180); e.press(A,released=1500)
        e.press(A,released=100); e.press(A,released=100)
        e.press(SELECT,START,released=100)
        s,w,p=snap()
        original=r.capture()[1]; old=r.world(original)
        assert row(s,w,58) != (0,0,0,0) and row(s,w,58) != row(original,old,58)
        assert row(original,old,58)==row(original,old,40), "original view ground horizon changed"
        e.snapshot("01_chase_vs_original")
        px0,py0=position(s,w)
        slot0=p["slot"]
        h0=angle(s,w)
        key({UP,DOWN},18)
        s,w,p=snap()
        assert p["slot"]==slot0 and position(s,w)==(px0,py0), "opposing walk input moved the ANT.EYE pilot"
        key({L,R},18)
        s,w,p=snap()
        assert position(s,w)==(px0,py0), "opposing sidesteps moved the ANT.EYE pilot"
        key({LEFT,RIGHT},18)
        s,w,p=snap()
        assert angle(s,w)==h0, "opposing turns rotated the ANT.EYE camera"
        key({RIGHT},1)
        s,w,p=snap()
        yaw=(angle(s,w)-h0)&255
        assert yaw<=1, ("neutral turn chord charged acceleration",yaw)
        key(set(),1)
        s,w,p=snap()
        print("mGBA: opposing axes neutral, single-direction turn resumes without acceleration",flush=True)
        h=angle(s,w); before=row(s,w,95)
        key({SELECT,RIGHT,UP},24);e.snapshot("02_orbit")
        s,w,rot=snap()
        assert angle(s,w)!=h and (rot["slot"],rot["x"],rot["y"])==(p["slot"],p["x"],p["y"]), "orbit unexpectedly steered the pilot"
        assert before != row(s,w,95), "orbit did not rotate the camera"
        orbited=angle(s,w)
        key({SELECT,LEFT,RIGHT,UP,DOWN},12)
        s,w,held=snap()
        assert angle(s,w)==orbited and held["slot"]==p["slot"], "opposed orbit caused movement or worker swap"
        key(set(),8); s,w,p2=snap()
        assert p2["slot"]==p["slot"], "orbit release was interpreted as a worker swap"
        # Select combined with locomotion is not a tap to change pilots.
        # Releasing either key first must not throw the current worker away.
        for after_chord in ({UP}, set()):
            chord_slot=snap()[2]["slot"]
            key({SELECT,UP},6)
            key(after_chord,5); key(set(),4)
            w=r.world(r.capture()[0])
            assert w["eye_ctl"]==chord_slot, ("Select+walk release changed pilot",chord_slot,w["eye_ctl"])
        print("mGBA: Select+walk keeps the current pilot on both releases",flush=True)
        key({SELECT},4);key(set(),4)
        # Select cycles living workers and then the queen's view (no pilot).
        # When the pilot was the last worker, step on past the queen.
        for _ in range(3):
            w=r.world(r.capture()[0])
            if pilots(w)[0] is not None: break
            assert w["eye_tab"] and w["display_mode"]==1, "solo eye is not running"
            key({SELECT},4);key(set(),4)
        assert snap()[2]["slot"]!=p["slot"], "plain Select no longer cycles workers"
        print("mGBA: chase rendering, original camera, orbit without movement, and Select tap PASS",flush=True)
        s,w,p=snap()
        deliveries=r.value(s,"e_del")
        replans=[]
        for attempt in range(5):
            route=path(s,w,p)
            # The live colony is not frozen for this test. Replan only if
            # another worker collected the chosen berry in the meantime;
            # arriving at a still-present berry without pickup is a failure.
            assert route, "planned food already under the pilot but not picked up"
            for cell in route:
                drive(cell)
                s,w,p=snap()
                if r.array(s,"ant")[p["slot"]*10+4]:
                    break
            if r.array(s,"ant")[p["slot"]*10+4]:
                break
            tx,ty=route[-1]
            assert (p["x"],p["y"])==(tx,ty), ("route ended at wrong tile",p,route[-1])
            assert not r.array(s,"food")[ty*128+tx], ("real berry stayed on pilot tile without pickup",tx,ty)
            replans.append([tx,ty])
            print(f"mGBA: another worker reached berry {tx},{ty} before pilot; replanning ({attempt+1})",flush=True)
        assert r.array(s,"ant")[p["slot"]*10+4], "Never picked up a berry after five legal food routes"
        e.snapshot("03_berry_in_jaws")
        for cell in path(s,w,p,home=True):
            drive(cell)
            s,w,p=snap()
            if r.value(s,"e_del") != deliveries:
                break
        assert r.value(s,"e_del")==deliveries+1,"Return to the nest did not deliver"
        e.snapshot("04_berry_delivered")
        print("mGBA: pilot picked up a berry and delivered it to the nest PASS",flush=True)
        old_scent=r.value(s,"e_sc")
        key({B},16)
        ss,ww,pp=snap()
        assert r.value(ss,"e_sc")==((old_scent+1)&255), "scent feedback must fire once on the occupied tile"
        assert r.array(ss,"ph")[pp["y"]*128+pp["x"]]>0, "current worker's real tile has no pheromone"
        assert (pp["x"],pp["y"],pp["slot"])==(p["x"],p["y"],p["slot"])
        key({B},16); final,_,_=snap()
        assert r.value(final,"e_sc")==r.value(ss,"e_sc"), "stationary scent hold repeats feedback"
        key(set(),8); e.snapshot("05_placed_scent_no_repeat")
        print("mGBA: stationary scent marks the current worker tile once and does not retrigger while held",flush=True)
        (out/"route-result.json").write_text(json.dumps({
            "result":"PASS","opposed_axes_neutral":True,"opposed_modifier_kept_orbit":True,
            "first_yaw_after_opposed_turn":yaw,"orbit_did_not_move_worker":True,"tap_selected_another_worker":True,
            "consumed_berry_replans":replans,"berry_delivered":True,
            "scent_cell":[pp["x"],pp["y"]],"scent_count_before":old_scent,
            "scent_count_after":r.value(ss,"e_sc"),"hold_duplicated_feedback":False,
        },indent=2)+"\n")
    finally:
        e.lib.retro_unload_game();e.lib.retro_deinit()

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("rom","elf","core","out"):
        p.add_argument(key,type=pathlib.Path)
    a=p.parse_args()
    run(a.rom.resolve(),a.elf.resolve(),a.core.resolve(),a.out.resolve())
