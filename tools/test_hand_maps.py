"""Every hand-made map: both nests, a walkable route between them, and berries
your ants can reach without changing the land (ants climb one level at a time
and never walk on water, exactly like bfs_run in src/main.c)."""
import re, sys
from collections import deque
src = open('src/maps.h').read()
H = {'w': 0, 's': 1, 'g': 2, 'f': 2, 'Y': 2, 'R': 2, 'h': 3}
maps = re.findall(r'\{"([^"]+)", "([^"]+)", (\d+), (\d+),\n((?:\s+"[a-zA-Z]+"\n)+)', src)
assert len(maps) >= 6, len(maps)
assert '#define NHAND0 3' in src
fail = 0
for name, desc, w, h, rows in maps:
    w, h = int(w), int(h)
    cells = ''.join(re.findall(r'"([a-zA-Z]+)"', rows))
    assert len(cells) == w * h, (name, len(cells))
    assert len(desc) <= 26 and len(name) <= 11, name
    g = [[H[cells[y * w + x]] for x in range(w)] for y in range(h)]
    def find(c):
        i = cells.find(c); assert i >= 0 and cells.count(c) == 1, (name, c); return i % w, i // w
    (yx, yy), (rx, ry) = find('Y'), find('R')
    seen = {(yx, yy)}; q = deque([(yx, yy)])
    while q:
        x, y = q.popleft()
        for nx, ny in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in seen and g[ny][nx] and abs(g[ny][nx] - g[y][x]) <= 1:
                seen.add((nx, ny)); q.append((nx, ny))
    food = [(i % w, i // w) for i, c in enumerate(cells) if c == 'f']
    reach = sum(f in seen for f in food)
    ok = (rx, ry) in seen and reach >= 3
    fail += not ok
    print(f"{name:16s} route={'yes' if (rx, ry) in seen else 'NO'} berries {reach}/{len(food)} reachable")
sys.exit(1 if fail else 0)
