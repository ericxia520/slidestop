import random
from collections import deque
from v3_room import make_room, landable, DIRS
from v4_gen import sample, slide

def bfs_path(g, li, full, S, lamp_wall):
    """返回最优路径的状态序列，以及每个状态的剩余最少步"""
    W = len(g[0]); H = len(g)
    start = (S[0], S[1], 0)
    dist = {start: 0}
    par = {start: None}
    q = deque([start])
    win = None
    while q:
        st = q.popleft()
        x, y, m = st
        for dx, dy in DIRS:
            cx, cy, cm = slide(g, W, H, li, x, y, m, dx, dy, lamp_wall)
            if (cx, cy) == (x, y):
                continue
            if g[cy][cx] == 'E' and cm == full:
                win = st
                dist[('WIN',)] = dist[st] + 1
                par[('WIN',)] = st
                q.clear()
                break
            nxt = (cx, cy, cm)
            if nxt not in dist:
                dist[nxt] = dist[st] + 1
                par[nxt] = st
                q.append(nxt)
    if win is None:
        return None, None
    path = []
    st = ('WIN',)
    while st is not None:
        path.append(st)
        st = par[st]
    path.reverse()
    return path, dist

def state_min(g, li, full, st, lamp_wall):
    W = len(g[0]); H = len(g)
    if st == ('WIN',):
        return 0
    seen = {st: 0}
    q = deque([st])
    while q:
        cur = q.popleft()
        x, y, m = cur
        for dx, dy in DIRS:
            cx, cy, cm = slide(g, W, H, li, x, y, m, dx, dy, lamp_wall)
            if (cx, cy) == (x, y):
                continue
            if g[cy][cx] == 'E' and cm == full:
                return seen[cur] + 1
            nxt = (cx, cy, cm)
            if nxt not in seen:
                seen[nxt] = seen[cur] + 1
                q.append(nxt)
    return -1

def metrics(g, li, full, S, lamp_wall):
    path, dist = bfs_path(g, li, full, S, lamp_wall)
    if not path:
        return None
    W = len(g[0]); H = len(g)
    total_bad = 0; forced_steps = 0; steps = len(path) - 1
    for st in path[:-1]:
        if st == ('WIN',):
            continue
        x, y, m = st
        rem = state_min(g, li, full, st, lamp_wall)
        good = 0; bad = 0
        for dx, dy in DIRS:
            cx, cy, cm = slide(g, W, H, li, x, y, m, dx, dy, lamp_wall)
            if (cx, cy) == (x, y):
                continue
            if g[cy][cx] == 'E' and cm == full:
                r = 0
            else:
                r = state_min(g, li, full, (cx, cy, cm), lamp_wall)
            if r < 0:
                bad += 1
            elif r <= rem - 1:
                good += 1
            else:
                bad += 1
        total_bad += bad
        if good == 1:
            forced_steps += 1
    return {"min": steps, "bad": total_bad, "bad_per_step": total_bad/max(1, steps),
            "forced_ratio": forced_steps/max(1, steps)}

def run(lamp_wall, n, seed):
    rng = random.Random(seed)
    out = []
    while len(out) < n:
        W, H = rng.choice([(7, 9), (9, 9)])
        s = sample(rng, W, H, rng.choice([5, 7, 9]), rng.choice([1, 2, 3]), lamp_wall)
        if not s:
            continue
        g = make_room(random.Random(0), W, H, 0)
        # 重建同一张图不可行，直接在 sample 里返回图
        out.append(s)
    return out

if __name__ == "__main__":
    pass