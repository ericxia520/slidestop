import json
from ice import slide, solve, state_min

DIRNAME = {(1,0):"ArrowRight", (-1,0):"ArrowLeft", (0,1):"ArrowDown", (0,-1):"ArrowUp"}

def load(i):
    lv = json.load(open("levels_v2.json", encoding="utf-8"))[i]
    g = [list(r) for r in lv["rows"]]
    S = E = None; lamps = []
    for y, row in enumerate(g):
        for x, c in enumerate(row):
            if c == "S": S = (x, y)
            elif c == "E": E = (x, y)
            elif c == "F": lamps.append((x, y))
    li = {p: k for k, p in enumerate(lamps)}
    full = (1 << len(lamps)) - 1
    return g, li, full, S, E

def path_dirs(i):
    g, li, full, S, E = load(i)
    m = solve(g, li, full, S, True, want_path=True)
    if isinstance(m, tuple):
        n, path = m
    else:
        return None
    W, H = len(g[0]), len(g)
    dirs = []
    for a, b in zip(path, path[1:]):
        if b == ('WIN',):
            # 最后一步是进入 E，方向由上一状态与 E 的相对位置决定
            x, y, _ = a
            # 重新算一次：用 state_min 保证正确
            break
        x, y, _ = a
        nx, ny, _ = b
        if nx > x: dirs.append("ArrowRight")
        elif nx < x: dirs.append("ArrowLeft")
        elif ny > y: dirs.append("ArrowDown")
        elif ny < y: dirs.append("ArrowUp")
    # 补最后一步
    x, y, mk = path[-2]
    for (dx, dy), nm in (((1,0),"ArrowRight"), ((-1,0),"ArrowLeft"), ((0,1),"ArrowDown"), ((0,-1),"ArrowUp")):
        cx, cy, cm = slide(g, li, full, x, y, mk, dx, dy, True)
        if (cx, cy) == E and cm == full:
            dirs.append(nm)
            break
    return dirs

def bad_first(i):
    g, li, full, S, E = load(i)
    out = []
    for (dx, dy), nm in (((1,0),"ArrowRight"), ((-1,0),"ArrowLeft"), ((0,1),"ArrowDown"), ((0,-1),"ArrowUp")):
        cx, cy, cm = slide(g, li, full, S[0], S[1], 0, dx, dy, True)
        if (cx, cy) == S: continue
        if g[cy][cx] == 'E' and cm == full: continue
        r = state_min(g, li, full, (cx, cy, cm), True)
        if r < 0:
            out.append(nm)
    return out

for i in range(3):
    print("L%d path:" % (i+1), path_dirs(i))
for i in [3, 6, 9]:
    print("L%d dead-first:" % (i+1), bad_first(i))