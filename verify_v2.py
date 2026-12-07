"""独立复核：不复用 ice.py，重写一遍规则，逐关算最少步"""
import json, sys
from collections import deque

def parse(rows):
    g = [list(r) for r in rows]
    S = E = None
    lamps = []
    for y, row in enumerate(g):
        for x, c in enumerate(row):
            if c == 'S': S = (x, y)
            elif c == 'E': E = (x, y)
            elif c == 'F': lamps.append((x, y))
    return g, S, E, lamps

def min_steps(rows):
    g, S, E, lamps = parse(rows)
    H, W = len(g), len(g[0])
    idx = {p: i for i, p in enumerate(lamps)}
    ALL = (1 << len(lamps)) - 1
    start = (S[0], S[1], 0)
    dist = {start: 0}
    q = deque([start])
    while q:
        x, y, m = q.popleft()
        d = dist[(x, y, m)]
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            cx, cy, cm = x, y, m
            while True:
                nx, ny = cx + dx, cy + dy
                if not (0 <= nx < W and 0 <= ny < H): break
                ch = g[ny][nx]
                if ch == '#': break
                if (nx, ny) in idx and (cm >> idx[(nx, ny)]) & 1: break
                if ch == 'E' and cm != ALL: break
                cx, cy = nx, ny
                if (cx, cy) in idx: cm |= 1 << idx[(cx, cy)]
                if ch == 'E': break
            if (cx, cy) == (x, y): continue
            if g[cy][cx] == 'E' and cm == ALL:
                return d + 1
            st = (cx, cy, cm)
            if st not in dist:
                dist[st] = d + 1
                q.append(st)
    return -1

def main():
    with open("levels_v2.json", encoding="utf-8") as f:
        levels = json.load(f)
    bad = 0
    total = 0
    for lv in levels:
        # 宽度一致性
        widths = {len(r) for r in lv["rows"]}
        m = min_steps(lv["rows"])
        total += m
        ok = (m == lv["min"])
        if not ok: bad += 1
        print("#%02d  declared %2d  verified %2d  lamps %d  %s" % (
            lv["id"], lv["min"], m, lv["lamps"], "OK" if ok else "MISMATCH"))
        if len(widths) != 1:
            print("   WIDTH MISMATCH", widths)
    print("\nlevels %d  mismatches %d  total min steps %d  avg %.1f" % (
        len(levels), bad, total, total/len(levels)))
    return 0 if bad == 0 else 1

if __name__ == "__main__":
    sys.exit(main())