# -*- coding: utf-8 -*-
"""用完美迷宫（单格走廊）生成冰面关卡候选，并统计最少步数"""
import random
from thin_ice_solver import solve


def carve(cells_n, rnd, braid=0.0):
    """cells_n x cells_n 的迷宮单元，返回 (2n+1)x(2n+1) 字符网格"""
    w = 2 * cells_n + 1
    g = [['#'] * w for _ in range(w)]
    stack = [(1, 1)]
    g[1][1] = '.'
    visited = {(1, 1)}
    while stack:
        r, c = stack[-1]
        nbrs = []
        for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            nr, nc = r + dr, c + dc
            if 1 <= nr < w - 1 and 1 <= nc < w - 1 and (nr, nc) not in visited:
                nbrs.append((nr, nc, dr, dc))
        if not nbrs:
            stack.pop()
            continue
        nr, nc, dr, dc = rnd.choice(nbrs)
        g[r + dr // 2][c + dc // 2] = '.'
        g[nr][nc] = '.'
        visited.add((nr, nc))
        stack.append((nr, nc))
    return g, w


def add_s_t(g, w, rnd):
    free = [(r, c) for r in range(1, w - 1) for c in range(1, w - 1) if g[r][c] == '.']
    if len(free) < 8:
        return None
    s, t = rnd.sample(free, 2)
    g2 = [row[:] for row in g]
    g2[s[0]][s[1]] = 'S'
    g2[t[0]][t[1]] = 'T'
    return [''.join(row) for row in g2]


if __name__ == '__main__':
    rnd = random.Random(9981)
    pool = {}
    tries = 0
    for _ in range(6000):
        n = rnd.choice([3, 4])
        g, w = carve(n, rnd)
        rows = add_s_t(g, w, rnd)
        if not rows:
            continue
        tries += 1
        m, cnt = solve(rows, 0, max_depth=8)
        if m is None or m > 6:
            continue
        if cnt > 2:
            continue
        pool.setdefault(m, [])
        if len(pool[m]) < 5:
            pool[m].append((rows, cnt))
    print(f'可用 {tries} 张，分布：', {k: len(v) for k, v in sorted(pool.items())})
    for k in sorted(pool):
        print(f'\n===== 最少 {k} 步 =====')
        for rows, cnt in pool[k]:
            print('\n'.join(rows))
            print(f'-- 解数 {cnt}\n')