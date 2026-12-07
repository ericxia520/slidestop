# -*- coding: utf-8 -*-
"""按目标最少步数生成《薄冰》候选关卡"""
import random
import sys
from levels_solver import solve

DIRS = [('U', -1, 0), ('D', 1, 0), ('L', 0, -1), ('R', 0, 1)]


def build(size, wall_p, rnd):
    """size = 内部边长，外圈为岩壁"""
    g = [['#'] * (size + 2) for _ in range(size + 2)]
    for r in range(1, size + 1):
        for c in range(1, size + 1):
            g[r][c] = '#' if rnd.random() < wall_p else '.'
    free = [(r, c) for r in range(1, size + 1) for c in range(1, size + 1) if g[r][c] == '.']
    if len(free) < 8:
        return None
    # 冰格连通性检查（4 邻接，忽略墙）
    seen = {free[0]}
    stack = [free[0]]
    while stack:
        r, c = stack.pop()
        for _, dr, dc in DIRS:
            n = (r + dr, c + dc)
            if n in free and n not in seen:
                seen.add(n)
                stack.append(n)
    if len(seen) < len(free) * 0.7:
        return None
    s, t = rnd.sample(sorted(free), 2)
    g[s[0]][s[1]] = 'S'
    g[t[0]][t[1]] = 'T'
    return [''.join(row) for row in g]


def analyze(rows):
    mn, cnt, paths = solve(rows, max_depth=14)
    return mn, cnt, paths


def gen(target, size, wall_p, want=6, tries=40000, seed=0):
    rnd = random.Random(seed)
    out = []
    for _ in range(tries):
        rows = build(size, wall_p, rnd)
        if not rows:
            continue
        mn, cnt, paths = analyze(rows)
        if mn != target:
            continue
        if cnt > 3:
            continue
        # 排除目标就在起点同行同列且一次直达的情况（除 target==1）
        if target > 1 and cnt >= 1:
            pass
        out.append((rows, mn, cnt, paths))
        if len(out) >= want:
            break
    return out


if __name__ == '__main__':
    spec = [(1, 4, 0.0, 3), (2, 4, 0.25, 4), (3, 4, 0.3, 4), (4, 5, 0.3, 4),
            (5, 5, 0.32, 4), (6, 5, 0.35, 4), (7, 5, 0.35, 3)]
    for target, size, wp, want in spec:
        print(f'\n===== 目标最少步 {target}（内部 {size}x{size}，墙率 {wp}）=====')
        res = gen(target, size, wp, want=want, seed=target * 17 + size)
        for rows, mn, cnt, paths in res:
            print('\n'.join(rows))
            print(f'-- 最少步 {mn}，解数 {cnt}，最优解 {paths}')
            print()
        sys.stdout.flush()