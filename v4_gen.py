import random
from collections import deque
from v3_room import make_room, landable, solve, DIRS

def slide(g, W, H, li, x, y, m, dx, dy, lamp_wall):
    """返回滑行终点与掩码，以及是否踩到 E"""
    cx, cy, cm = x, y, m
    while True:
        nx, ny = cx+dx, cy+dy
        if not (0 <= nx < W and 0 <= ny < H):
            break
        c = g[ny][nx]
        if c == '#':
            break
        if lamp_wall and (nx, ny) in li and (cm >> li[(nx, ny)]) & 1:
            break
        if c == 'E' and cm != 1:
            break
        cx, cy = nx, ny
        if (cx, cy) in li:
            cm |= 1 << li[(cx, cy)]
        if c == 'E':
            break
    return cx, cy, cm

def sample(rng, W, H, nrock, nlamp, lamp_wall):
    g = make_room(rng, W, H, nrock)
    lc = sorted(landable(g, W, H))
    if len(lc) < 8:
        return None
    rng.shuffle(lc)
    S = lc[0]
    lamps = lc[1:1+nlamp]
    li = {p: i for i, p in enumerate(lamps)}
    full = (1 << nlamp) - 1
    best = None
    for E in lc[1+nlamp:]:
        gg = [row[:] for row in g]
        gg[E[1]][E[0]] = 'E'
        b = solve(gg, li, full, (S[0], S[1], 0), lamp_wall)
        if b < 0:
            continue
        if best is None or b > best[0]:
            best = (b, E)
    if not best:
        return None
    b, E = best
    return {"min": b, "E": E, "S": S, "lamps": lamps, "W": W, "H": H, "nlamp": nlamp}

def run(lamp_wall, n=800, seed=5):
    rng = random.Random(seed)
    res = []
    tries = 0
    while len(res) < n and tries < n*40:
        tries += 1
        W, H = rng.choice([(7, 9), (7, 9), (9, 9), (5, 9)])
        s = sample(rng, W, H, rng.choice([5, 7, 9]), rng.choice([1, 1, 2, 2, 3]), lamp_wall)
        if s:
            res.append(s)
    ms = [r["min"] for r in res]
    print("lamp_wall=%s  found %d / tries %d  (rate %.1f%%)" % (lamp_wall, len(res), tries, 100*len(res)/tries))
    if res:
        ms_sorted = sorted(ms)
        print("  min avg %.1f  median %d  max %d" % (sum(ms)/len(ms), ms_sorted[len(ms_sorted)//2], max(ms)))
        for th in (6, 8, 10, 12):
            print("  min>=%d : %.0f%%" % (th, 100*sum(1 for m in ms if m >= th)/len(ms)))
    return res

if __name__ == "__main__":
    run(False)
    run(True)