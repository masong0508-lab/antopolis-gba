"""Exercise the production ANT.EYE tile selection and packed invalidation on host."""
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
src = (root / "src/main.c").read_text()
constants = src[src.index("#define FT8 "):src.index("static void floor_tiles(void)")]
constants = "\n".join(line for line in constants.splitlines() if not line.startswith("#define EYE_FLOOR_MAP"))
nest = next(line for line in src.splitlines() if line.startswith("static u8 is_nest(")) + "\n" + next(
    line for line in src.splitlines() if line.startswith("static u8 near_nest("))
floor = src[src.index("static u8 floor_cell(u8 wx"):src.index("static void sky_init(void)")]
floor = floor.replace("static u8 floor_cell(u8 wx, u8 wy) {", "static u8 floor_cell(u8 wx, u8 wy) { ++floor_calls;")
fixture = (root / "tools/test_eye_baked_floor.c.in").read_text()
fixture = fixture.replace("/* ACTUAL CONSTANTS */", constants).replace("/* ACTUAL NEST */", nest)
fixture = fixture.replace("/* ACTUAL FLOOR */", floor)
with tempfile.TemporaryDirectory() as tmp:
    program = Path(tmp) / "floor.c"
    binary = Path(tmp) / "floor-tests"
    program.write_text(fixture)
    subprocess.run([os.getenv("HOSTCC", "cc"), "-std=c99", "-Wall", "-Wextra", "-Werror",
                    "-pedantic", "-O2", "-fsanitize=undefined", "-fno-sanitize-recover=all",
                    "-I", str(root / "src"), str(program), "-o", str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
