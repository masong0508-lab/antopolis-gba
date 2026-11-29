#!/usr/bin/env python3
"""Run the production map handlers, order panel, terrain tools and army tick on the host."""
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile

from test_army_dispatch import ROOT, function


def body(source, name, replacement):
    old = function(source, name)
    return source.replace(old, old[:old.index("{") + 1] + replacement + "}")


def native(tmp):
    world = (ROOT / "src/main.c").read_text()
    empire = (ROOT / "src/empire.c").read_text()
    # Replace the clock, keypad and memory-mapped video/audio with host storage.
    world = body(world, "vsync", "")
    world = re.sub(r"^void \*(?:memcpy|memset)\([^\n]+", "", world, flags=re.M)
    empire = body(empire, "ewait_clear", "")
    empire = body(empire, "ekey", "assert(key_count); emp_ = *test_keys++; key_count--; return 1;")
    registers = {"IO8(a)": "test_io8[a]", "IO16(a)": "test_io16[(a)/2]",
                 "OBJPAL": "test_palette", "OAMR": "test_oam"}
    registers.update({f"BGMAP{i}": f"test_map[{i}]" for i in range(4)})
    for name, array in registers.items():
        world, count = re.subn(r"^#define " + re.escape(name) + r"\s+.*", "#define " + name + " " + array,
                               world, flags=re.M)
        assert count == 1, name
    for name, counter in (("sfx_deny", "denials"), ("sfx_alarm", "alarms")):
        old = function(world, name)
        world = world.replace(old, old.replace("{", "{ " + counter + "++;", 1))
    # Count queue pops on the old single-pass field and its transactional successor.
    search = "route_search" if "static u16 route_search(" in empire else "efield"
    old = function(empire, search)
    assert old.count("while (hd < tl) {") == 1
    empire = empire.replace(old, old.replace("while (hd < tl) {", "while (hd < tl) { expansions++;"))
    gate = "if (ea[j].alive && ea[j].team) break;"
    empire = empire.replace(gate, "if ((hostile_checks++, ea[j].alive) && ea[j].team) break;")
    marker = "// towers and spitter nests shoot"
    start = empire.index(marker)
    end = empire.index("static void eslice_run", start)
    defense = empire[start:end]
    for token, counter in (("EB *b2 =", "buildings"), ("EA *e = &ea[j];", "slots")):
        assert defense.count(token) == 1
        defense = defense.replace(token, counter + "++; " + token)
    empire = empire[:start] + defense + empire[end:]
    (tmp / "empire.c").write_text(empire)
    pre = """#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
static unsigned denials, alarms, expansions, buildings, slots, hostile_checks, key_count;
static const uint16_t *test_keys;
static uint8_t test_io8[1024];
static uint16_t test_io16[512],test_map[4][1024],test_palette[256],test_oam[512];
"""
    fixture = (ROOT / "tools/army_routes.c").read_text()
    (tmp / "routes.c").write_text(pre + world.replace("int main(void)", "int cartridge_main(void)") + fixture)
    exe = tmp / "routes"
    subprocess.run([*shlex.split(os.environ.get("HOSTCC", "cc")), "-std=c99", "-O1",
                    "-Wno-pointer-to-int-cast", "-Wno-int-to-pointer-cast", "-ffunction-sections", "-fdata-sections", "-Wl,--gc-sections",
                    "-I", str(ROOT / "src"), str(tmp / "routes.c"), str(ROOT / "src/logo.c"),
                    "-o", str(exe)], check=True)
    return exe


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        exe = native(Path(tmp))
        cases = sys.argv[1:] or ["water", "isolated", "rivals", "shores", "home", "dig",
                                  "bridges", "flood", "distance", "reuse", "defense", "peace",
                                  "interrupted", "reset", "empty-flood", "adjacent-home"]
        failures = [case for case in cases if subprocess.run([exe, case]).returncode]
        if failures:
            sys.exit("Failed routes: " + ", ".join(failures))
