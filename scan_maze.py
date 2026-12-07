# -*- coding: utf-8 -*-
"""高墙率（迷宫状）快速筛选：裂冰必要的关卡"""
import random
from find_hole_levels import build, solve_cap

rnd = random.Random(4242)
hits = []
tried = 0
for i in range(6000):
    size = rnd.choice([4, 5, 5])
    wp = rnd.uniform(0.40, 0.58)
    rows = build(size, wp, rnd)
    if not rows:
        continue
    tried += 1
    m2 = solve_cap(rows, 2)
    if m2 is None or m2 > 7:
        continue
    m9 = solve_cap(rows, 9)
    if m9 is None or m2 <= m9:
        continue
    hits.append((m2, m9, rows))

print(f'尝试 {tried} 张，命中 {len(hits)} 张')
for m2, m9, rows in hits[:12]:
    print(f'\n--- 需裂冰 {m2} 步 / 不裂冰 {m9} 步 ---')
    print('\n'.join(rows))