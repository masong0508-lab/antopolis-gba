#!/usr/bin/env python3
"""Run the boot-time affine setup and prove live sprites preserve its slots."""
from pathlib import Path
import re
import subprocess
import tempfile

sources = {p: p.read_text() for p in Path("src").glob("*.c")}
s = sources[Path("src/main.c")]
m = re.search(r"static void eye_matrices_init\(void\) \{.*?\n\}",s, re.S)
assert m, "all 128 affine slot stores still occur per live ANT.EYE frame"
assert s.count("eye_matrices_init();") == 1 and "view_init(); eye_matrices_init();" in s
for name,source in sources.items():
    if name.name == "main.c":
        source = source[:m.start()] + source[m.end():]
    for expression in re.findall(r"\boam\[([^\]]+)\]",source):
        if expression == '128 * 4':
            continue
        assert not expression.strip().endswith(("+ 3", "+3")), (name, expression)
        if expression.isdecimal(): assert int(expression) % 4 != 3
scales = re.search(r"static const s16 EYSCALE\[16\] = [^;]+;",s)[0]
with tempfile.TemporaryDirectory() as temp:
    p=Path(temp)/"test.c"; exe=str(p.with_suffix(""))
    p.write_text('''#include <stdint.h>
#include <assert.h>
typedef uint8_t u8; typedef uint16_t u16; typedef int16_t s16;
static u16 oam[512];
''' + scales + m[0] + '''
int main(void) {
 for(unsigned i=0;i<512;i++) oam[i]=0xaaaa;
 eye_matrices_init();
 for(unsigned i=0;i<512;i++) {
  unsigned matrix=i/16, part=i%16;
  u16 expect=0xaaaa;
  if(part==3) expect=(u16)(matrix>=16?-EYSCALE[matrix&15]:EYSCALE[matrix&15]);
  if(part==7||part==11) expect=0;
  if(part==15) expect=(u16)EYSCALE[matrix&15];
  assert(oam[i]==expect);
 }
 return 0;
}''')
    subprocess.run(["cc","-Werror","-Wall","-Wextra",str(p),"-o",exe],check=True)
    subprocess.run([exe],check=True)
print("32 affine matrices initialized once; no animation writes to matrix slots")
