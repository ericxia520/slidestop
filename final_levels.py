# -*- coding: utf-8 -*-
"""《薄冰》12 关正式题库生成 + 验收表"""
import random
from maze_gen import carve
from multi_goal import solve as solve_multi
from thin_ice_solver import solve as solve_single

rnd = random.Random(20261206)


def maze(n):
    return carve(n, rnd)


def place_single(g, w):
    free = [(r, c) for r in range(1, w - 1) for c in range(1, w - 1) if g[r][c] == '.']
    if len(free) < 8:
        return None
    s, t = rnd.sample(free, 2)
    g2 = [row[:] for row in g]
    g2[s[0]][s[1]] = 'S'
    g2[t[0]][t[1]] = 'T'
    return [''.join(row) for row in g2]


def place_multi(g, w, ngoal):
    free = [(r, c) for r in range(1, w - 1) for c in range(1, w - 1) if g[r][c] == '.']
    if len(free) < 6 + ngoal:
        return None
    picks = rnd.sample(free, 2 + ngoal)
    g2 = [row[:] for row in g]
    g2[picks[0][0]][picks[0][1]] = 'S'
    for gr, gc in picks[1:1 + ngoal]:
        g2[gr][gc] = 'F'
    g2[picks[-1][0]][picks[-1][1]] = 'E'
    return [''.join(row) for row in g2]


def find(target, kind, ngoal=2, tries=8000):
    for _ in range(tries):
        n = rnd.choice([3, 4])
        g, w = maze(n)
        if kind == 'single':
            rows = place_single(g, w)
            if not rows:
                continue
            m, cnt = solve_single(rows, 0, max_depth=10)
            if m == target and cnt == 1:
                return rows, m, cnt, 1
        else:
            rows = place_multi(g, w, ngoal)
            if not rows:
                continue
            m = solve_multi(rows, 2, max_depth=12)
            if m == target:
                return rows, m, None, ngoal
    return None


SPEC = [
    ('01 第一步', 'single', 1, 1, 0),
    ('02 拐角', 'single', 2, 1, 0),
    ('03 绕行', 'single', 3, 1, 0),
    ('04 回廊', 'single', 4, 1, 0),
    ('05 长路', 'single', 5, 1, 0),
    ('06 折返', 'single', 6, 1, 0),
    ('07 两盏灯', 'multi', 4, 2, 1),
    ('08 顺序', 'multi', 5, 2, 1),
    ('09 三岔', 'multi', 6, 2, 1),
    ('10 分离', 'multi', 7, 2, 1),
    ('11 绕圈', 'multi', 8, 2, 1),
    ('12 收束', 'multi', 9, 2, 1),
]

print('| 关卡 | 火盆 | 最少步 | 3星 | 2星 | 1星 | 预算上限 |')
print('|---|---|---|---|---|---|---|')
results = []
for name, kind, target, ngoal, _ in SPEC:
    got = find(target, kind, ngoal)
    if not got:
        print(f'| {name} | {ngoal} | 未找到 | | | | |')
        continue
    rows, m, cnt, ng = got
    star3, star2 = m, m + 1
    star1 = m + 3
    results.append({'name': name, 'rows': rows, 'min': m, 'goals': ng,
                    'budget': m + 3, 'star3': star3, 'star2': star2, 'star1': star1})
    print(f'| {name} | {ng} | {m} | {star3} | {star2} | {star1} | {m+3} |')

print('\n\n===== 关卡图（# 岩石，. 冰面，S 起点，T 火堆，F 火盆，E 出口）=====\n')
for r in results:
    print(r['name'])
    print('\n'.join(r['rows']))
    print()

tm = sum(r['min'] for r in results)
print(f'关卡数 {len(results)}，最少步合计 {tm}，平均 {tm/len(results):.2f} 步')