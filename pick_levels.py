# -*- coding: utf-8 -*-
"""筛选 12 关：前 6 关滑动可解，后 6 关必须用凿子"""
import random
from thin_ice_solver import solve, DIRS

rnd = random.Random(778899)


def build(size, wp):
    g = [['#'] * (size + 2) for _ in range(size + 2)]
    for r in range(1, size + 1):
        for c in range(1, size + 1):
            g[r][c] = '#' if rnd.random() < wp else '.'
    free = [(r, c) for r in range(1, size + 1) for c in range(1, size + 1) if g[r][c] == '.']
    if len(free) < 10:
        return None
    seen, stack = {free[0]}, [free[0]]
    while stack:
        r, c = stack.pop()
        for _, dr, dc in DIRS:
            n = (r + dr, c + dc)
            if n in free and n not in seen:
                seen.add(n)
                stack.append(n)
    if len(seen) < len(free) * 0.75:
        return None
    s, t = rnd.sample(sorted(free), 2)
    g[s[0]][s[1]] = 'S'
    g[t[0]][t[1]] = 'T'
    return [''.join(row) for row in g]


plain = {}      # 不用凿子可解
need_chip = {}  # 必须用凿子

for i in range(30000):
    size = rnd.choice([4, 5])
    wp = rnd.uniform(0.20, 0.42)
    rows = build(size, wp)
    if not rows:
        continue
    m0, _ = solve(rows, 0, max_depth=7)
    m1, _ = solve(rows, 1, max_depth=7)
    if m0 is not None and 1 <= m0 <= 6 and len(plain.get(m0, [])) < 4:
        plain.setdefault(m0, []).append(rows)
    if m0 is None and m1 is not None and 2 <= m1 <= 6 and len(need_chip.get(m1, [])) < 4:
        need_chip.setdefault(m1, []).append((rows, m1))
    if sum(len(v) for v in plain.values()) >= 20 and sum(len(v) for v in need_chip.values()) >= 16:
        break

print('===== A. 不用凿子可解 =====')
for k in sorted(plain):
    print(f'\n### 最少 {k} 步')
    for rows in plain[k]:
        print('\n'.join(rows))
        print()

print('\n===== B. 必须用凿子（不用凿子无解）=====')
for k in sorted(need_chip):
    print(f'\n### 用 1 次凿子后最少 {k} 步')
    for rows, m1 in need_chip[k]:
        print('\n'.join(rows))
        print()