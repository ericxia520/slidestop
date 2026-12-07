# -*- coding: utf-8 -*-
"""在迷宫关卡里找：不用凿子无解、用 1 次凿子可解 的关卡"""
import random
from thin_ice_solver import solve
from maze_gen import carve, add_s_t

rnd = random.Random(31415)
hits = {}
tested = 0
for _ in range(20000):
    n = rnd.choice([3, 4])
    g, w = carve(n, rnd)
    rows = add_s_t(g, w, rnd)
    if not rows:
        continue
    tested += 1
    m0, _ = solve(rows, 0, max_depth=9)
    if m0 is not None:
        continue
    m1, cnt = solve(rows, 1, max_depth=9)
    if m1 is None or m1 > 7 or cnt > 2:
        continue
    hits.setdefault(m1, [])
    if len(hits[m1]) < 4:
        hits[m1].append(rows)

print(f'测试 {tested} 张，命中 {sum(len(v) for v in hits.values())} 张')
for k in sorted(hits):
    print(f'\n===== 必须凿冰，最少 {k} 步 =====')
    for rows in hits[k]:
        print('\n'.join(rows))
        print()