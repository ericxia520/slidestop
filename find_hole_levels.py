# -*- coding: utf-8 -*-
"""筛选：必须制造裂冰（洞）才能真正最优的关卡"""
import random
import sys
from levels_solver import solve, parse, DIRS


def build(size, wall_p, rnd):
    g = [['#'] * (size + 2) for _ in range(size + 2)]
    for r in range(1, size + 1):
        for c in range(1, size + 1):
            g[r][c] = '#' if rnd.random() < wall_p else '.'
    free = [(r, c) for r in range(1, size + 1) for c in range(1, size + 1) if g[r][c] == '.']
    if len(free) < 10:
        return None
    seen = {free[0]}
    stack = [free[0]]
    while stack:
        r, c = stack.pop()
        for _, dr, dc in DIRS:
            n = (r + dr, c + dc)
            if n in free and n not in seen:
                seen.add(n)
                stack.append(n)
    if len(seen) < len(free) * 0.8:
        return None
    s, t = rnd.sample(sorted(free), 2)
    g[s[0]][s[1]] = 'S'
    g[t[0]][t[1]] = 'T'
    return [''.join(row) for row in g]


def solve_cap(rows, cap, max_depth=14):
    """把承重统一改为 cap 再求解：cap 很大时等价于「冰不会裂」"""
    import levels_solver as ls
    cells, start, target = parse(rows)
    for k in list(cells):
        if cells[k] not in ('#', 'T'):
            cells[k] = cap
    # 重新跑 BFS
    from collections import deque
    frontier = [(start, cells)]
    seen = {ls.key(cells, start)}
    depth = 0
    while frontier and depth < max_depth:
        depth += 1
        nxt = []
        for pos, cs in frontier:
            for name, dr, dc in DIRS:
                npos, ncs, win, passed = ls.slide(cs, pos, (dr, dc))
                if not passed or npos == pos:
                    continue
                if win:
                    return depth
                k = ls.key(ncs, npos)
                if k in seen:
                    continue
                seen.add(k)
                nxt.append((npos, ncs))
        frontier = nxt
    return None


def scan():
    rnd = random.Random(20261206)
    found = {}
    for _ in range(120000):
        size = rnd.choice([4, 5, 5, 5])
        wp = rnd.uniform(0.22, 0.38)
        rows = build(size, wp, rnd)
        if not rows:
            continue
        m2 = solve_cap(rows, 2)
        m9 = solve_cap(rows, 9)
        if m2 is None or m9 is None:
            continue
        if m2 > m9:  # 必须靠裂冰
            found.setdefault(m2, [])
            if len(found[m2]) < 3:
                found[m2].append((rows, m2, m9))
        if sum(len(v) for v in found.values()) > 30:
            break
    for k in sorted(found):
        print(f'\n### 最少步 {k}（不裂冰需 {found[k][0][2]} 步）')
        for rows, m2, m9 in found[k]:
            print('\n'.join(rows))
            print(f'-- 需裂冰：{m2} 步；不裂冰：{m9} 步\n')
    sys.stdout.flush()


if __name__ == '__main__':
    scan()