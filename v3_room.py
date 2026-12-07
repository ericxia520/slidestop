import random
from collections import deque

DIRS = ((1,0),(-1,0),(0,1),(0,-1))

def make_room(rng, W, H, nrock):
    g = [['#']*W for _ in range(H)]
    for y in range(1, H-1):
        for x in range(1, W-1):
            g[y][x] = '.'
    spots = [(x, y) for y in range(1, H-1) for x in range(1, W-1)]
    rng.shuffle(spots)
    for i in range(nrock):
        x, y = spots[i]
        g[y][x] = '#'
    return g

def landable(g, W, H):
    out = set()
    for y in range(H):
        for x in range(W):
            if g[y][x] != '.':
                continue
            for dx, dy in DIRS:
                nx, ny = x+dx, y+dy
                if not (0 <= nx < W and 0 <= ny < H) or g[ny][nx] == '#':
                    out.add((x, y)); break
    return out

def connected(g, W, H):
    st = None
    for y in range(H):
        for x in range(W):
            if g[y][x] == '.':
                st = (x, y); break
        if st: break
    seen = {st}; q = deque([st])
    while q:
        x, y = q.popleft()
        for dx, dy in DIRS:
            nx, ny = x+dx, y+dy
            if 0 <= nx < W and 0 <= ny < H and g[ny][nx] == '.' and (nx, ny) not in seen:
                seen.add((nx, ny)); q.append((nx, ny))
    return all(g[y][x] != '.' or (x, y) in seen for y in range(H) for x in range(W))

def solve(g, li, full, start, lamp_wall):
    W = len(g[0]); H = len(g)
    x0, y0, m0 = start
    seen = {(x0, y0, m0)}
    q = deque([(x0, y0, m0, 0)])
    while q:
        x, y, m, d = q.popleft()
        for dx, dy in DIRS:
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
                if c == 'E' and cm != full:
                    break
                cx, cy = nx, ny
                if (cx, cy) in li:
                    cm |= 1 << li[(cx, cy)]
                if c == 'E':
                    break
            if (cx, cy) == (x, y):
                continue
            if g[cy][cx] == 'E' and cm == full:
                return d+1
            k = (cx, cy, cm)
            if k not in seen:
                seen.add(k); q.append((cx, cy, cm, d+1))
    return -1

def first_move_stats(g, li, full, S, base, lamp_wall):
    opt = trap = 0
    W = len(g[0]); H = len(g)
    for dx, dy in DIRS:
        cx, cy, cm = S[0], S[1], 0
        while True:
            nx, ny = cx+dx, cy+dy
            if not (0 <= nx < W and 0 <= ny < H):
                break
            c = g[ny][nx]
            if c == '#':
                break
            if lamp_wall and (nx, ny) in li and (cm >> li[(nx, ny)]) & 1:
                break
            if c == 'E' and cm != full:
                break
            cx, cy = nx, ny
            if (cx, cy) in li:
                cm |= 1 << li[(cx, cy)]
            if c == 'E':
                break
        if (cx, cy) == S:
            continue
        if g[cy][cx] == 'E' and cm == full:
            r = 0
        else:
            r = solve(g, li, full, (cx, cy, cm), lamp_wall)
        if r < 0:
            trap += 1
        elif r == base - 1:
            opt += 1
    return opt, trap

def sample(rng, W, H, nrock, nlamp, lamp_wall):
    g = make_room(rng, W, H, nrock)
    if not connected(g, W, H):
        return None
    lc = sorted(landable(g, W, H))
    if len(lc) < 6:
        return None
    rng.shuffle(lc)
    E = lc[0]
    S = rng.choice([c for c in lc if c != E])
    lamps = [c for c in lc if c not in (S, E)][:nlamp]
    if len(lamps) < nlamp:
        return None
    li = {p: i for i, p in enumerate(lamps)}
    full = (1 << nlamp) - 1
    base = solve(g, li, full, (S[0], S[1], 0), lamp_wall)
    if base < 0:
        return None
    opt, trap = first_move_stats(g, li, full, S, base, lamp_wall)
    return {"min": base, "opt": opt, "trap": trap, "W": W, "H": H, "nlamp": nlamp}

def run(lamp_wall, n=1500, seed=11):
    rng = random.Random(seed)
    res = []
    for _ in range(n*6):
        if len(res) >= n:
            break
        W, H = rng.choice([(7, 9), (7, 9), (9, 9), (5, 9)])
        s = sample(rng, W, H, rng.choice([6, 8, 10, 12]), rng.choice([1, 1, 2, 2, 3]), lamp_wall)
        if s:
            res.append(s)
    if not res:
        print("no levels"); return res
    ms = [r["min"] for r in res]
    forced = sum(1 for r in res if r["opt"] == 1)
    trapped = sum(1 for r in res if r["trap"] >= 1)
    many = sum(1 for r in res if r["trap"] >= 2)
    print("rule lamp_wall=%s | levels %d" % (lamp_wall, len(res)))
    print("  min steps avg %.1f  max %d  (>=8: %.0f%%)" % (sum(ms)/len(ms), max(ms), 100*sum(1 for m in ms if m >= 8)/len(ms)))
    print("  only-one-right-first-move: %.0f%%   has-trap: %.0f%%   >=2-traps: %.0f%%" % (100*forced/len(res), 100*trapped/len(res), 100*many/len(res)))
    return res

if __name__ == "__main__":
    run(False)
    run(True)