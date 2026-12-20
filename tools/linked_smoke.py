#!/usr/bin/env python3
"""Headless *real libretro* two-GBA cable smoke test.

Runs two Antopolis ROMs inside the mGBA Splitscreen link-cable core.
The game's battery SRAM achievements are used as durable evidence of
a completed handshake (48) and entering first-person co-op (7).
This is emulator integration, not a hardware timing or FPS certification.
"""
from __future__ import annotations

import argparse
import ctypes as C
import json
import pathlib
import struct
import sys
import time
import zlib


class GameInfo(C.Structure):
    _fields_ = [
        ("path", C.c_char_p),
        ("data", C.c_void_p),
        ("size", C.c_size_t),
        ("meta", C.c_char_p),
    ]


class RetroVariable(C.Structure):
    _fields_ = [("key", C.c_char_p), ("value", C.c_char_p)]


EnvCallback = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
VideoCallback = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
AudioCallback = C.CFUNCTYPE(C.c_size_t, C.c_void_p, C.c_size_t)
PollCallback = C.CFUNCTYPE(None)
InputCallback = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)

# libretro joypad IDs; these are NOT the game's bitmask positions.
B, SELECT, START, UP, DOWN, LEFT, RIGHT, A, L, R = 0, 2, 3, 4, 5, 6, 7, 8, 10, 11
RETRO_GAME_TYPE_GBA_LINK_2P = 0x201
RETRO_MEMORY_SAVE_RAM = 0
RETRO_MEMORY_P2 = 0x100


def png565(pixels: bytes, width: int, height: int, pitch: int, dest: pathlib.Path):
    def chunk(tag: bytes, data: bytes):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)

    scan = bytearray()
    for y in range(height):
        scan.append(0)
        for x in range(width):
            off = y * pitch + x * 2
            v = pixels[off] | (pixels[off + 1] << 8)
            scan.extend((
                ((v >> 11) & 31) * 255 // 31,
                ((v >> 5) & 63) * 255 // 63,
                (v & 31) * 255 // 31,
            ))
    dest.write_bytes(
        b"\x89PNG\r\n\x1a\n" +
        chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)) +
        chunk(b"IDAT", zlib.compress(bytes(scan), 3)) +
        chunk(b"IEND", b"")
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("rom", type=pathlib.Path)
    parser.add_argument("core", type=pathlib.Path)
    parser.add_argument("--out", type=pathlib.Path, default=pathlib.Path("build/link-smoke"))
    parser.add_argument("--legacy-guest", type=pathlib.Path)
    parser.add_argument("--scenario", choices=["co-op", "chase"], default="co-op")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    rom = args.rom.resolve().read_bytes()
    if rom[0xAC:0xB0] != b"EANT":
        raise RuntimeError("wrong GBA game code: expected EANT")
    lib = C.CDLL(str(args.core.resolve()))
    report = {"rom": args.rom.name, "core": args.core.name, "screens": {}, "observations": []}
    state = {"keys": [set(), set()], "frame": 0, "last": None, "width": 0, "height": 0, "pitch": 0}
    options = {
        b"splitscreen_players": b"2",
        b"splitscreen_layout": b"2x1",
        b"splitscreen_overlays": b"off",
        b"splitscreen_fs_assist": b"off",
        b"splitscreen_audio": b"player 1",
    }
    save_dir = str(args.out.resolve()).encode()

    @EnvCallback
    def environment(command, data):
        cmd = command & 0xFFFF
        if cmd == 15:  # GET_VARIABLE
            v = C.cast(data, C.POINTER(RetroVariable)).contents
            value = options.get(v.key)
            if value is None:
                return False
            v.value = value
            return True
        if cmd in (9, 31):  # GET_SYSTEM_DIRECTORY, GET_SAVE_DIRECTORY
            C.cast(data, C.POINTER(C.c_char_p))[0] = save_dir
            return True
        if cmd == 10:  # SET_PIXEL_FORMAT: RGB565 = 2
            return C.cast(data, C.POINTER(C.c_uint))[0] == 2
        if cmd == 17:  # GET_VARIABLE_UPDATE
            C.cast(data, C.POINTER(C.c_bool))[0] = False
            return True
        if cmd == 52:  # GET_CORE_OPTIONS_VERSION: use legacy vars
            return False
        if cmd in (16, 32, 34, 37, 61, 64):  # SET_... callbacks
            return True
        return False

    @VideoCallback
    def video(data, w, h, pitch):
        if data and w and h:
            state["last"] = C.string_at(data, pitch * h)
            state["width"] = int(w)
            state["height"] = int(h)
            state["pitch"] = int(pitch)

    @AudioCallback
    def audio(data, count):
        return count

    @PollCallback
    def poll():
        pass

    @InputCallback
    def input_state(port, device, index, button):
        if device == 1 and port < 2 and button in state["keys"][port]:
            return 1
        return 0

    lib.retro_set_environment.argtypes = [EnvCallback]
    lib.retro_set_video_refresh.argtypes = [VideoCallback]
    lib.retro_set_audio_sample_batch.argtypes = [AudioCallback]
    lib.retro_set_input_poll.argtypes = [PollCallback]
    lib.retro_set_input_state.argtypes = [InputCallback]
    lib.retro_set_environment(environment)
    lib.retro_set_video_refresh(video)
    lib.retro_set_audio_sample_batch(audio)
    lib.retro_set_input_poll(poll)
    lib.retro_set_input_state(input_state)
    lib.retro_init()

    lib.retro_load_game_special.argtypes = [C.c_uint, C.POINTER(GameInfo), C.c_size_t]
    lib.retro_load_game_special.restype = C.c_bool
    lib.retro_get_memory_data.argtypes = [C.c_uint]
    lib.retro_get_memory_data.restype = C.c_void_p
    lib.retro_get_memory_size.argtypes = [C.c_uint]
    lib.retro_get_memory_size.restype = C.c_size_t

    # Hold the cartridge backing memory alive until the core has copied it.
    cartridge = C.create_string_buffer(rom)
    name = str(args.rom.resolve()).encode()
    guest_path = args.legacy_guest or args.rom
    guest_rom = guest_path.resolve().read_bytes()
    if guest_rom[0xAC:0xB0] != b"EANT":
        raise RuntimeError("wrong GBA guest game code: expected EANT")
    guest = C.create_string_buffer(guest_rom)
    report["guest_rom"] = guest_path.name
    games = (GameInfo * 2)(
        GameInfo(name, C.cast(cartridge, C.c_void_p), len(rom), None),
        GameInfo(str(guest_path.resolve()).encode(), C.cast(guest, C.c_void_p), len(guest_rom), None),
    )
    if not lib.retro_load_game_special(RETRO_GAME_TYPE_GBA_LINK_2P, games, 2):
        raise RuntimeError("mGBA Splitscreen rejected its two-ROM GBA subsystem")

    def tick(frames):
        start = time.perf_counter()
        for _ in range(frames):
            lib.retro_run()
            state["frame"] += 1
            if (state["frame"] & 63) == 0 and time.perf_counter() - start > 35:
                raise TimeoutError("linked core stalled or ran extremely slowly")
        return round(time.perf_counter() - start, 3)

    def press(*buttons, ports=(0, 1), held=3, released=14):
        for port in ports:
            state["keys"][port] = set(buttons)
        tick(held)
        state["keys"] = [set(), set()]
        tick(released)

    def snapshot(label):
        pixels, w, h, pitch = (state[k] for k in ("last", "width", "height", "pitch"))
        if pixels is None or w < 480 or h < 160:
            raise RuntimeError("linked core did not produce a 2-player 480x160 frame")
        name = args.out / (label + ".png")
        png565(pixels, w, h, pitch, name)
        width = w // 2
        left = b"".join(pixels[y * pitch:y * pitch + 2 * width] for y in range(h))
        right = b"".join(pixels[y * pitch + 2 * width:y * pitch + 4 * width] for y in range(h))
        report["screens"][label] = {
            "frame": state["frame"], "dimensions": [w, h],
            "p1_crc32": hex(zlib.crc32(left)), "p2_crc32": hex(zlib.crc32(right)),
            "different": left != right,
            "png": name.name,
        }
        print("SCREEN", label, report["screens"][label], flush=True)

    def save_info():
        found = []
        for mem_id in (RETRO_MEMORY_SAVE_RAM, RETRO_MEMORY_P2):
            pointer = lib.retro_get_memory_data(mem_id)
            length = lib.retro_get_memory_size(mem_id)
            if not pointer or length < 9306:
                raise RuntimeError("linked core did not expose both GBA SRAMs; cannot confirm multiplayer")
            buf = C.string_at(pointer, 9306)
            found.append({
                "sram_marker": buf[:4].hex(),
                "link_achievement_48": bool(buf[9302] & 1),  # ach2 bit 16
                "ant_eye_achievement_7": bool(buf[56] & 0x80),
                "achievement_tag": buf[9304:9306].decode("ascii", "replace"),
            })
        return found

    try:
        # The boot logo lasts longer than 500 emulated frames. Pressing
        # navigation keys before the HOME screen was ready accidentally
        # opened a locked Antverse card rather than the multiplayer lobby.
        report["boot_seconds"] = tick(850)
        snapshot("01_title")
        report["observations"].append({"after_title": save_info()})
        # Both ROMs: select bottom-left title card "2 PLAYER".
        press(DOWN)
        press(A)
        tick(100)
        snapshot("02_multiplayer_menu")
        # Menu order: VERSUS -> CO-OP CLASSIC -> DUAL VIEW.
        press(RIGHT)
        if args.scenario == "chase":
            press(RIGHT)  # explicit asymmetric map/first-person mode
        press(DOWN)      # second row: PLAY ON
        if args.scenario == "co-op":
            press(RIGHT)  # SAME GBA -> LINK CABLE (dual-view is link-only)
        snapshot("03_link_selected")
        press(START)
        # The link handshake may complete long before the deterministic
        # world builder finishes its map/ant/path generation on BOTH GBAs.
        # Never inject SELECT+START on the loading-facts screen.
        report["link_wait_seconds"] = tick(1300)
        snapshot("04_after_link")
        report["link_sram"] = save_info()
        print("LINK SRAM", json.dumps(report["link_sram"]), flush=True)
        # Both achievements are written by the game itself when the lobby
        # completes, NOT by the harness or emulator.
        if not all(x["link_achievement_48"] for x in report["link_sram"]):
            raise AssertionError("GBA cable handshake or linked lobby did not complete on BOTH consoles")
        # Antopolis pauses at "A GO ON" after map generation. Both consoles
        # must confirm before subsequent input reaches the new match.
        press(A, ports=(0, 1))
        tick(120)
        snapshot("05_map_ready" if args.scenario == "co-op" else "05_chase_rules")
        if args.scenario == "chase":
            # A single Ready cannot launch an expedition. Stagger the
            # consoles deliberately; the guide must wait for the scout.
            press(A, ports=(0,))
            tick(65)
            report["guide_only_ready"] = save_info()
            if report["guide_only_ready"][1]["ant_eye_achievement_7"]:
                raise AssertionError("DUAL VIEW started before both peers confirmed Ready")
            snapshot("05a_waiting_for_scout_ready")
            press(A, ports=(1,))
            tick(120)
            snapshot("06_cat_map_vs_mouse_eye")
            report["eye_sram"] = save_info()
            if not report["eye_sram"][1]["ant_eye_achievement_7"]:
                raise AssertionError("P2 scout never entered first-person ANT EYE")
            if report["eye_sram"][0]["ant_eye_achievement_7"]:
                raise AssertionError("P1 guide incorrectly switched out of the map view")
            if not report["screens"]["06_cat_map_vs_mouse_eye"]["different"]:
                raise AssertionError("2D guide and 3D scout have identical pictures")
            state["keys"][0] = {LEFT}
            state["keys"][1] = {UP}
            tick(80)
            state["keys"] = [set(), set()]
            press(B, ports=(0,))  # guide's FIND SCOUT shortcut
            press(A, ports=(1,), held=20)  # scout sprint
            snapshot("07_guide_finds_scout_sprints")
            # Let the 90-second expedition run to its round result. Neither input
            # controller quits, so the timer (or in-world game result) must
            # bring both linked emulators to the SAME result card.
            report["round_one_seconds"] = tick(5500)
            snapshot("08_first_round_result")
            # Scorecards also require BOTH acknowledgements. The guide
            # confirms first; then the scout triggers the shared transition.
            press(A, ports=(0,))
            tick(65)
            snapshot("08a_waiting_for_scout_result")
            press(A, ports=(1,))
            tick(1300)
            snapshot("09_second_arena_loaded")
            press(A, ports=(0, 1))
            tick(120)
            snapshot("10_swapped_role_rules")
            # In the swapped round P2 confirms first, then P1 as scout.
            press(A, ports=(1,))
            tick(65)
            report["swapped_guide_only_ready"] = save_info()
            if report["swapped_guide_only_ready"][0]["ant_eye_achievement_7"]:
                raise AssertionError("P1 entered ANT EYE without confirming swapped role")
            press(A, ports=(0,))
            tick(120)
            snapshot("11_roles_swapped")
            report["round_two_sram"] = save_info()
            if not report["round_two_sram"][0]["ant_eye_achievement_7"]:
                raise AssertionError("P1 did not become the 3D scout in run two")
            if not report["screens"]["11_roles_swapped"]["different"]:
                raise AssertionError("roles swapped but two views became identical")
            # Scout P1 quits safely; both must leave the session together.
            press(START, ports=(0,))
            tick(90)
            snapshot("12_return_from_hunt")
            report["result"] = "PASS: real linked 2D/3D DUAL VIEW expedition, input, role swap, safe exit"
        else:
            # Classic co-op: both players enter independent ANT EYE cameras.
            press(SELECT, START, ports=(0,), held=4)
            tick(100)
            snapshot("06_two_pilots")
            report["eye_sram"] = save_info()
            if not all(x["ant_eye_achievement_7"] for x in report["eye_sram"]):
                raise AssertionError("linked 3D co-op did not start on BOTH consoles")
            state["keys"][0] = {UP}
            state["keys"][1] = {RIGHT}
            tick(75)
            state["keys"] = [set(), set()]
            press(A, ports=(0,))
            press(B, ports=(1,), held=25)
            snapshot("07_independent_controls")
            press(START, ports=(1,))
            tick(90)
            snapshot("08_back_to_map")
            report["result"] = "PASS: dual-core cable lobby + synchronized ANT EYE entered on both GBAs"
        report["end_sram"] = save_info()
    except Exception as exc:
        report["result"] = "FAIL: " + repr(exc)
        raise
    finally:
        report["total_frames"] = state["frame"]
        (args.out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report, indent=2), flush=True)
        lib.retro_unload_game()
        lib.retro_deinit()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("SMOKE TEST FAILED:", repr(exc), file=sys.stderr, flush=True)
        sys.exit(1)
