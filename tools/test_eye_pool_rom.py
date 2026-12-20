#!/usr/bin/env python3
"""Select the authored Moat and capture actual terrain/ants/food/OAM fingerprints.
Run once for each ROM and compare matched states by camera.
"""
import hashlib
import argparse
import ctypes
import json
import pathlib
import struct

from linked_smoke import A, SELECT, START, LEFT, RIGHT, DOWN
from test_editor_roundtrip import EditorEmulator
from test_eye_terrain import ReadOnlyState, Symbols, options_fixture

SCALES = (3276,2621,2114,1724,1394,1110,897,728,585,471,381,307,248,199,161,130)
EXPECTED = [(signed * pa,0,0,pa) for signed in (1,-1) for pa in SCALES]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("rom","elf","core","out"): p.add_argument(key,type=pathlib.Path)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    e=EditorEmulator(a.rom.resolve(),a.core.resolve(),a.out.resolve())
    state=ReadOnlyState(e,Symbols(a.elf.resolve(),a.rom.resolve()))
    report=[]
    camera_fingerprints=[]
    def check(name, view):
        for port,s in enumerate(state.capture()):
            # Split-core serialization stores 1 KiB OAM at 0xC00,
            # after IO and palette; verify both the DMA source and result.
            shadow=struct.unpack("<512H", state.array(s,"oam"))
            actual=struct.unpack("<512H", s[0xC00:0x1000])
            for result,kind in ((shadow,"shadow"),(actual,"visible")):
                mats=[tuple(struct.unpack("<h",struct.pack("<H",h))[0] for h in result[i+3:i+16:4])
                      for i in range(0,512,16)]
                assert mats==EXPECTED,(name,port,kind)
            if view:
                assert state.world(s)["display_mode"] == 1
                assert state.world(s)["eye_tab"]
                assert any((shadow[i]&0x300)==0x300 for i in range(0,512,4)), (name,port)
        report.append(name)
    try:
        e.tick(1); options_fixture(e)
        ptr,_=e.memory(1)
        ctypes.memmove(ptr+9342,b"VW\x01\xfe",4)
        e.tick(850)
        check("both boots",False)
        e.press(A,released=180)
        e.press(DOWN,released=40)
        for _ in range(16):
            if all(state.value(ss,"mapt")==4 for ss in state.capture()): break
            e.keys=[{RIGHT},{RIGHT}]
            e.tick(12)
            e.keys=[set(),set()]
            e.tick(125)
        for ss in state.capture(): assert state.value(ss,"mapt")==4,state.value(ss,"mapt")
        e.press(A,released=1500)
        e.press(A,released=100); e.press(A,released=100)
        check("both overhead maps",False)
        for cycle in range(3):
            e.press(SELECT,START,released=100)
            check(f"both ANT.EYE cameras entry {cycle+1}",True)
            e.press(RIGHT,released=8)
            e.press(LEFT,released=8)
            check(f"both cameras after turns {cycle+1}",True)
            if cycle==0:
                e.snapshot("ant-eye-chase-and-original")
                for port,ss in enumerate(state.capture(),1):
                    data={field:hashlib.sha256(state.array(ss,field)).hexdigest()
                          for field in ("hgt","ant","food","oam")}
                    data.update(port=port,frame=state.value(ss,"frc"))
                    camera_fingerprints.append(data)
            e.press(START,released=100)
            check(f"both overhead maps returned {cycle+1}",False)
        (a.out/"matrices.json").write_text(json.dumps({"passed":report,"matrix_checks":len(report)*128,"camera_fingerprints":camera_fingerprints},indent=2))
        print(f"mGBA: {len(report)*128} shadow and hardware OAM matrices exact across boot, both lenses and three re-entries")
    finally:
        e.lib.retro_unload_game(); e.lib.retro_deinit()

if __name__=="__main__":
    main()
