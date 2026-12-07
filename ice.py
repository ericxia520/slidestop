"""薄冰 v2 关卡实验台：开阔房间 + 滑行 + 点灯封路"""
import random
from collections import deque

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def make_room(rng, W, H, nrock):
    g = [['#'] * W for _ in range(H)]
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            g[y][x] = '.'
    spots = [(x, y) for y in range(1, H - 1) for x in range(1, W - 1)]
    rng.shuffle(spots)
    for i in range(min(nrock, len(spots))):
        x, y = spots[i]
        g[y][x] = '#'
    return g


def landable(g):
    W, H = len(g[0]), len(g)
    out = []
    for y in range(H):
        for x in range(W):
            if g[y][x] != '.':
                continue
            for dx, dy in DIRS:
                nx, ny = x + dx, y + dy
                if not (0 <= nx < W and 0 <= ny < H) or g[ny][nx] == '#':
                    out.append((x, y))
                    break
    return out


def slide(g, li, full, x, y, m, dx, dy, lamp_wall):
    W, H = len(g[0]), len(g)
    cx, cy, cm = x, y, m
    while True:
        nx, ny = cx + dx, cy + dy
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
    return cx, cy, cm


def solve(g, li, full, S, lamp_wall, want_path=False):
    start = (S[0], S[1], 0)
    dist = {start: 0}
    par = {start: None}
    q = deque([start])
    while q:
        st = q.popleft()
        x, y, m = st
        for dx, dy in DIRS:
            cx, cy, cm = slide(g, li, full, x, y, m, dx, dy, lamp_wall)
            if (cx, cy) == (x, y):
                continue
            if g[cy][cx] == 'E' and cm == full:
                if want_path:
                    path = [st]
                    p = par[st]
                    while p is not None:
                        path.append(p)
                        p = par[p]
                    path.reverse()
                    path.append(('WIN',))
                    return dist[st] + 1, path
                return dist[st] + 1
            nxt = (cx, cy, cm)
            if nxt not in dist:
                dist[nxt] = dist[st] + 1
                par[nxt] = st
                q.append(nxt)
    return (-1, None) if want_path else -1


def state_min(g, li, full, st, lamp_wall):
    if st == ('WIN',):
        return 0
    seen = {st}
    q = deque([(st, 0)])
    while q:
        cur, d = q.popleft()
        x, y, m = cur
        for dx, dy in DIRS:
            cx, cy, cm = slide(g, li, full, x, y, m, dx, dy, lamp_wall)
            if (cx, cy) == (x, y):
                continue
            if g[cy][cx] == 'E' and cm == full:
                return d + 1
            nxt = (cx, cy, cm)
            if nxt not in seen:
                seen.add(nxt)
                q.append((nxt, d + 1))
    return -1


def metrics(g, li, full, S, lamp_wall):
    b, path = solve(g, li, full, S, lamp_wall, want_path=True)
    if b < 0:
        return None
    bad_total = 0
    forced = 0
    steps = b
    for st in path[:-1]:
        x, y, m = st
        rem = state_min(g, li, full, st, lamp_wall)
        good = bad = 0
        for dx, dy in DIRS:
            cx, cy, cm = slide(g, li, full, x, y, m, dx, dy, lamp_wall)
            if (cx, cy) == (x, y):
                continue
            if g[cy][cx] == 'E' and cm == full:
                r = 0
            else:
                r = state_min(g, li, full, (cx, cy, cm), lamp_wall)
            if r < 0 or r > rem - 1:
                bad += 1
            else:
                good += 1
        bad_total += bad
        if good == 1:
            forced += 1
    return {"min": b, "bad": bad_total, "bad_per_step": bad_total / max(1, steps),
            "forced": forced / max(1, steps)}


def sample(rng, W, H, nrock, nlamp, lamp_wall):
    g = make_room(rng, W, H, nrock)
    lc = landable(g)
    if len(lc) < 10:
        return None
    rng.shuffle(lc)
    S = lc[0]
    lamps = lc[1:1 + nlamp]
    li = {p: i for i, p in enumerate(lamps)}
    full = (1 << nlamp) - 1
    best = None
    for E in lc[1 + nlamp:]:
        gg = [row[:] for row in g]
        gg[E[1]][E[0]] = 'E'
        b = solve(gg, li, full, S, lamp_wall)
        if b < 0:
            continue
        if best is None or b > best[0]:
            best = (b, E, gg)
    if not best:
        return None
    b, E, gg = best
    return {"g": gg, "S": S, "E": E, "lamps": lamps, "full": full, "li": li,
            "min": b, "nlamp": nlamp, "lamp_wall": lamp_wall}


def render(lv):
    g = [row[:] for row in lv["g"]]
    for p in lv["lamps"]:
        g[p[1]][p[0]] = 'F'
    S = lv["S"]
    g[S[1]][S[0]] = 'S'
    return ["".join(r) for r in g]