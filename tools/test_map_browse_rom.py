import argparse
from pathlib import Path
from test_campaign_menu import expect_text
from test_editor_roundtrip import EditorEmulator
from linked_smoke import A, DOWN, LEFT, RIGHT

p=argparse.ArgumentParser()
for k in ("rom","core","out"): p.add_argument(k,type=Path)
a=p.parse_args()
e=EditorEmulator(*(getattr(a,k).resolve() for k in ("rom","core","out")))
try:
 e.tick(850)
 e.press(A,released=100)
 e.press(DOWN)
 expect_text(e,11,7,"1/12","first")
 e.press(LEFT,released=40)
 expect_text(e,10,7,"12/12","wrap")
 e.press(RIGHT,released=40)
 e.keys=[{RIGHT},{RIGHT}]
 e.tick(40)
 e.keys=[set(),set()]
 e.tick(65)
 # 1 initial step + repeats at held frames 19,24,29,34,39.
 for number in range(2,12):
  try: expect_text(e,11 if number<10 else 10,7,f"{number}/12","hold"); print("ACTUAL",number); break
  except AssertionError: pass
 else: raise AssertionError("No advanced map index")
 assert 4 <= number <= 8, number
 if number == 5: expect_text(e,5,8,"THE MOAT","selected map")
 e.snapshot("map-browse")
 before=e.last[0]
 e.press(A,released=110)
 assert e.last is not None and e.last[0] != before
 e.snapshot("selected-map-started")
 print("mGBA: map count, MY MAP wrap, repeat, selected-map label and transition into play passed")
finally:
 e.lib.retro_unload_game(); e.lib.retro_deinit()
