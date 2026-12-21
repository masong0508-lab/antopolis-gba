#!/usr/bin/env python3
"""Enter/cycle shipping ANT.EYE with one worker awaiting its drown slice."""
import argparse
import ctypes as C
import hashlib
import json
from pathlib import Path
import struct

from linked_smoke import A, DOWN, LEFT, SELECT, START
from test_editor_roundtrip import EditorEmulator, MYO, record
from test_eye_terrain import ReadOnlyState, Symbols, options_fixture


def restore(e, reader, index):
    """Set only one worker XY (and freeze the map before entry)."""
    n=e.lib.retro_serialize_size()
    p=C.create_string_buffer(n)
    assert e.lib.retro_serialize(p,n)
    blob=bytearray(p.raw)
    lengths=struct.unpack_from("<2I",blob,12); off=20
    for size in lengths:
        for label,extra,data in (("ant",index*10,b"\x06\x18"),("spd",0,b"\x00")):
            addr=reader.symbols.items[label][0]+extra
            if addr<0x03000000: k=off+0x21000+addr-0x02000000
            else: k=off+0x19000+addr-0x03000000
            blob[k:k+len(data)]=data
        off+=size
    buf=C.create_string_buffer(bytes(blob),len(blob))
    assert e.lib.retro_unserialize(buf,len(blob))


def play(rom,elf,core,out,mode):
    e=EditorEmulator(rom,core,out)
    r=ReadOnlyState(e,Symbols(elf,rom))
    e.lib.retro_unserialize.argtypes=[C.c_void_p,C.c_size_t]
    e.lib.retro_unserialize.restype=C.c_bool
    try:
        e.tick(1); options_fixture(e)
        cells=bytearray(b"w"*1024)
        for x in range(4,28):cells[26*32+x]=ord("g")
        for y in range(5,27):cells[y*32+27]=ord("g")
        cells[26*32+4],cells[5*32+27]=b"YR"
        m=record({"width":32,"height":32,"cells":cells})
        for port in (0,1):
            ptr,_=e.memory(port);C.memmove(ptr+MYO,m,len(m))
        e.tick(850);e.press(A,released=120);e.press(DOWN);e.press(LEFT)
        e.press(A,released=700);e.press(A,released=100);e.press(A,released=3)
        def read():
            return r.world(r.capture()[0])
        def dry_slots(world):
            ants=world["ant"]
            return [i for i in range(48) if ants[i*10+3] and not ants[i*10+2]
                    and world["hgt"][ants[i*10+1]*128+ants[i*10]]]
        if mode=="entry":
            assert 0 in dry_slots(read())
            restore(e,r,0)
            w=read()
            assert w["ant"][:4]==bytes((6,24,0,1)) and w["hgt"][24*128+6]==0
            expected=list(dry_slots(w))
            e.press(SELECT,START,released=12)
        else:
            e.press(SELECT,START,released=12)
            w=read()
            i=w["eye_ctl"]
            assert i<48 and w["display_mode"]==1
            choices=dry_slots(w)
            later=[j for j in choices if j>i]
            assert len(later)>=2,(i,choices)
            restore(e,r,later[0])
            assert read()["ant"][later[0]*10:later[0]*10+4]==bytes((6,24,0,1))
            expected=[later[1]]
            e.press(SELECT,released=12)
        w=read()
        e.snapshot(mode)
        assert w["display_mode"]==1 and w["eye_ctl"] in expected, (
            "ANT.EYE picked a wet worker instead of a dry pilot",mode,w["eye_ctl"],expected,w["st_lost"])
        assert w["eye_ctl"] in dry_slots(w)
        e.press(START,released=30)
        assert read()["display_mode"]!=1
        return {"case":mode,"selected_dry_slot":w["eye_ctl"],"despawn_slice_processed":w["st_lost"]>0}
    finally:
        e.lib.retro_unload_game();e.lib.retro_deinit()

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("rom","elf","core","out"):p.add_argument(k,type=Path)
    a=p.parse_args();rom,elf,core,out=(getattr(a,k).resolve() for k in ("rom","elf","core","out"))
    report={"result":"PASS","rom_sha256":hashlib.sha256(rom.read_bytes()).hexdigest(),
            "cases":[play(rom,elf,core,out/k,k) for k in ("entry","switch")]}
    (out/"dry-pilot.json").write_text(json.dumps(report,indent=2)+"\n");print(report)
