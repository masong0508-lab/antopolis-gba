from pathlib import Path
import subprocess, tempfile
s=Path("src/main.c").read_text()
assert "map_pos(mapt) + 1u" in s
assert "p |= ng_map_repeat(k, p, tsel, &map_repeat);" in s
helper=s[s.index("static u16 ng_map_repeat"):s.index("static u8 newgame_menu")]
code='''
#include <stdint.h>
#include <assert.h>
typedef uint8_t u8; typedef uint16_t u16;
#define J_LEFT 32
#define J_RIGHT 16
'''+helper+'''
int main(void) {
  u8 counter=0;
  for(unsigned i=0;i<680;i++) {
    unsigned r=ng_map_repeat(J_RIGHT, i==0?J_RIGHT:0u, 1, &counter);
    assert(r==((i>=18u && (i-18u)%5u==0)?J_RIGHT:0u));
  }
  assert(!ng_map_repeat(0,0,1,&counter) && !counter);
  for(unsigned i=0;i<20;i++) assert(!ng_map_repeat(J_LEFT,0,2,&counter) && !counter);
  assert(!ng_map_repeat(J_LEFT|J_RIGHT,0,1,&counter) && !counter);
  for(unsigned i=0;i<18;i++) assert(!ng_map_repeat(J_LEFT,i==0?J_LEFT:0u,1,&counter));
  assert(ng_map_repeat(J_LEFT,0,1,&counter)==J_LEFT);
}
'''
with tempfile.TemporaryDirectory() as d:
 p=Path(d); (p/"t.c").write_text(code)
 subprocess.run(["cc","-std=c99","-Wall","-Werror",str(p/"t.c"),"-o",str(p/"t")],check=True)
 subprocess.run([str(p/"t")],check=True)
print("Antopolis GBA map browse: precise hold cadence, wraparound counter, and other rows unaffected PASS")
