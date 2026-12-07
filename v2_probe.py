import random, json
from collections import deque

DIRS = ((1,0),(-1,0),(0,1),(0,-1))

def carve(rng, W, H):
    g = [['#']*W for _ in range(H)]
    sx, sy = 1, 1
    g[sy][sx] = '.'
    stack = [(sx, sy)]
    while stack:
        x, y = stack[-1]
        nb = []
        for dx, dy in ((2,0),(-2,0),(0,2),(0,-2)):
            nx, ny = x+dx, y+dy
            if 1 <= nx < W-1 and 1 <= ny < H-1 and g[ny][nx] == '#':
                nb.append((nx, ny, dx, dy))
        if not nb:
            stack.pop()
            continue
        nx, ny, dx, dy = rng.choice(nb)
        g[y+dy//2][x+dx//2] = '.'
        g[ny][nx] = '.'
        stack.append((nx, ny))
    return g

def solve_from(g, li, full, state):
    """state=(x,y,mask) -> min steps to win, or -1"""
    H = len(g); W = len(g[0])
    x0, y0, m0 = state
    if g[y0][x0] == 'E' and m0 == full:
        return 0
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
                if (nx, ny) in li and (m >> li[(nx, ny)]) & 1:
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
                seen.add(k)
                q.append((cx, cy, cm, d+1))
    return -1

def probe(g, S, lamps):
    li = {p: i for i, p in enumerate(lamps)}
    full = (1 << len(lamps)) - 1
    base = solve_from(g, li, full, (S[0], S[1], 0))
    if base < 0:
        return None
    opt = 0; wrong_legal = 0; dead = 0
    for dx, dy in DIRS:
        cx, cy, cm = S[0], S[1], 0
        while True:
            nx, ny = cx+dx, cy+dy
            if not (0 <= nx < len(g[0]) and 0 <= ny < len(g)):
                break
            c = g[ny][nx]
            if c == '#':
                break
            cx, cy = nx, ny
            if (cx, cy) in li:
                cm |= 1 << li[(cx, cy)]
            if c == 'E':
                break
        if (cx, cy) == S:
            dead += 1
            continue
        r = solve_from(g, li, full, (cx, cy, cm))
        if r < 0:
            wrong_legal += 1          # 看着能走，走进去就死
        elif r == base - 1:
            opt += 1
    return {"min": base, "opt_moves": opt, "traps": wrong_legal, "blocked": dead}

def gen(rng, W, H, nlamp):
    g = carve(rng, W, H)
    cells = [(x, y) for y in range(H) for x in range(W) if g[y][x] == '.']
    rng.shuffle(cells)
    picked = cells[:2+nlamp]
    S = picked[0]; E = picked[1]; lamps = picked[2:]
    return g, S, E, lamps

def render(g, S, E, lamps):
    rows = [row[:] for row in g]
    for (x, y) in lamps:
        rows[y][x] = 'F'
    rows[E[1]][E[0]] = 'E'
    rows[S[1]][S[0]] = 'S'
    return ["".join(r) for r in rows]

def main():
    rng = random.Random(20261206)
    stats = []
    tries = 0
    while len(stats) < 600 and tries < 60000:
        tries += 1
        W, H = (9, 9) if rng.random() < .6 else (7, 9)
        nlamp = rng.choice([1, 1, 2, 2, 3])
        g, S, E, lamps = gen(rng, W, H, nlamp)
        r = probe(g, S, lamps)
        if not r:
            continue
        if r["min"] < 3 or r["min"] > 18:
            continue
        stats.append((r["min"], r["opt_moves"], r["traps"], nlamp, W, H))
        if len(stats) % 100 == 0:
            print("collected", len(stats), flush=True)

    print("\n=== v2 rule: lamp becomes wall after lit ===")
    print("levels:", len(stats))
    ms = [s[0] for s in stats]
    print("min steps: avg %.1f  max %d" % (sum(ms)/len(ms), max(ms)))
    forced = sum(1 for s in stats if s[1] == 1)
    traps = sum(1 for s in stats if s[2] >= 1)
    print("only-one-right-first-move: %d (%.0f%%)" % (forced, 100*forced/len(stats)))
    print("has-at-least-one-trap:     %d (%.0f%%)" % (traps, 100*traps/len(stats)))
    print("avg traps per level: %.1f" % (sum(s[2] for s in stats)/len(stats)))

if __name__ == "__main__":
    main()