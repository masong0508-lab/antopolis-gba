#!/usr/bin/env python3
"""Run the live army panel and path searches with a native keypad/map fixture."""
from pathlib import Path
import os
import re
import shlex
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
EMPIRE = (ROOT / "src/empire.c").read_text()
WORLD = (ROOT / "src/main.c").read_text()


def function(source, name):
    header = re.search(r"^(?:IWRAMF )?static [^\n(]+?\b" + name + r"\([^)]*\)\s*\{", source, re.M)
    assert header, name
    end, depth = header.end(), 1
    while depth:
        depth += (source[end] == "{") - (source[end] == "}")
        end += 1
    return source[header.start():end]


def run(case):
    if case == "paths":
        scratch = re.search(r"static union\s*\{[^}]+\}\s*gen_scratch;", WORLD)
        pieces = [scratch.group(), *(function(WORLD, name) for name in
                  ("bfs_start", "bfs_run", "bfs_tick")), function(EMPIRE, "efield")]
    elif case == "panel":
        cursor_state = re.search(r"^typedef struct \{[^{}]+\} PSt;[^\n]*\nstatic PSt pst\[2\];", WORLD, re.M)
        assert cursor_state, "missing player cursor state"
        pieces = [cursor_state.group(), function(EMPIRE, "ps_save"), function(EMPIRE, "ps_load"),
                  EMPIRE[EMPIRE.index("static EA *new_army"):EMPIRE.index("static u16 my_troops")],
                  function(EMPIRE, "panel_open")]
        # The hardware-free fixture supplies efield; retain adjacent production
        # order handling, including builds where that logic lives in the map loops.
        after_field = EMPIRE.split(function(EMPIRE, "efield"), 1)[1]
        pieces.append(after_field[:after_field.index("static u8 step_down")])
        # Exercise the destination mode reached from each real map input loop.
        for source, name in ((EMPIRE, "emp_input"), ((ROOT / "src/city.c").read_text(), "city_input")):
            body = function(source, name)
            begin = body.index("if (etgt) {")
            end = body.index("} else if (eplace)", begin) + 1
            pieces.append(f"static void {name}_target(u16 pr) {{ {body[begin:end]} }}")
    else:
        raise ValueError(case)
    fixture = (ROOT / f"tools/army_dispatch_{case}.c").read_text()
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / (case + ".c")
        src.write_text(fixture.replace("/* PRODUCTION */", "\n".join(pieces)))
        exe = src.with_suffix("")
        subprocess.run([*shlex.split(os.environ.get("HOSTCC", "cc")), "-std=c99",
                        "-Wall", "-Wextra", "-Werror", "-pedantic", "-O2",
                        str(src), "-o", str(exe)], check=True)
        subprocess.run([str(exe)], check=True)


if __name__ == "__main__":
    for case in sys.argv[1:] or ("panel", "paths"):
        run(case)
