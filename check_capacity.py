# -*- coding: utf-8 -*-
"""检验：迷宫关卡里「踩两次就碎」是否真的改变最少步数"""
import random
from thin_ice_solver import solve
from find_hole_levels import solve_cap
from maze_gen import carve, add_s_t

rnd = random.Random(555)
same = 0
diff = 0
examples = []
for _ in range(2500):
    n = rnd.choice([3, 4])
    g, w = carve(n, rnd)
    rows = add_s_t(g, w, rnd)
    if not rows:
        continue
    m_limit = solve_cap(rows, 2, max_depth=9)
    m_free = solve_cap(rows, 9, max_depth=9)
    if m_limit is None or m_free is None:
        continue
    if m_limit == m_free:
        same += 1
    else:
        diff += 1
        if len(examples) < 3:
            examples.append((m_limit, m_free, rows))

total = same + diff
print(f'可比关卡 {total}：无差别 {same}，有差别 {diff}（{diff/total*100:.1f}%）')
for m_limit, m_free, rows in examples:
    print(f'\n承重2 需 {m_limit} 步，无限承重 {m_free} 步')
    print('\n'.join(rows))