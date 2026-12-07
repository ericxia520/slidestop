# -*- coding: utf-8 -*-
"""多目标版规则：需点亮全部火盆后到达出口；检验承重2是否成为有效杠杆"""
import random
from collections import deque
from maze_gen import carve

DIRS = [('U', -1, 0), ('D', 1, 0), ('L', 0, -1), ('R', 0, 1)]


def parse(rows):
    cells, start, goals, exits = {}, None, set(), set()
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == '#':
                cells[(r, c)] = '#'
            elif ch == 'F':          # 火盆
                cells[(r, c)] = 'F'
                goals.add((r, c))
            elif ch == 'E':          # 出口
                cells[(r, c)] = 'E'
                exits.add((r, c))
            else:
                cells[(r, c)] = 2
                if ch == 'S':
                    start = (r, c)
    return cells, start, goals, exits


def slide(cells, pos, d, remaining, exits):
    """返回 (新位置, 新格子, 新remaining, 是否通关, 是否移动)"""
    dr, dc = d
    new = dict(cells)
    r, c = pos
    moved = False
    rem = set(remaining)
    while True:
        nr, nc = r + dr, c + dc
        cell = new.get((nr, nc))
        if cell is None or cell == '#' or cell == 0:
            break
        r, c = nr, nc
        moved = True
        if cell == 'F':
            rem.discard((nr, nc))
            new[(nr, nc)] = 'F2'      # 已熄灭，仍可通行
            if not rem and (r, c) in exits:
                return (r, c), new, rem, True, True
            continue
        if cell == 'E':
            if not rem:
                return (r, c), new, rem, True, True
            continue
        if cell == 'F2':
            continue
        new[(nr, nc)] = cell - 1
    return (r, c), new, rem, False, moved


def solve(rows, cap=2, max_depth=14):
    cells, start, goals, exits = parse(rows)
    for k in list(cells):
        if isinstance(cells[k], int):
            cells[k] = cap
    k0 = (start, frozenset(goals),
          tuple(sorted((k, v) for k, v in cells.items() if not isinstance(v, int))))
    frontier = [(start, cells, frozenset(goals))]
    seen = {k0}
    depth = 0
    while frontier and depth < max_depth:
        depth += 1
        nxt = []
        for pos, cs, rem in frontier:
            for _, dr, dc in DIRS:
                npos, ncs, nrem, win, moved = slide(cs, pos, (dr, dc), rem, exits)
                if win:
                    return depth
                if not moved or npos == pos:
                    continue
                k = (npos, frozenset(nrem), tuple(sorted((a, b) for a, b in ncs.items() if not isinstance(b, int))))
                if k in seen:
                    continue
                seen.add(k)
                nxt.append((npos, ncs, nrem))
        frontier = nxt
    return None


def build(n, rnd, ngoals):
    g, w = carve(n, rnd)
    free = [(r, c) for r in range(1, w - 1) for c in range(1, w - 1) if g[r][c] == '.']
    if len(free) < 6 + ngoals:
        return None
    picks = rnd.sample(free, 1 + ngoals + 1)
    s = picks[0]
    goals = picks[1:1 + ngoals]
    exit_cell = picks[-1]
    g2 = [row[:] for row in g]
    g2[s[0]][s[1]] = 'S'
    for gr, gc in goals:
        g2[gr][gc] = 'F'
    g2[exit_cell[0]][exit_cell[1]] = 'E'
    return [''.join(row) for row in g2]


if __name__ == '__main__':
    rnd = random.Random(2468)
    same = diff = 0
    kept = []
    for _ in range(4000):
        n = rnd.choice([3, 4])
        rows = build(n, rnd, 2)
        if not rows:
            continue
        a = solve(rows, 2, 14)
        b = solve(rows, 9, 14)
        if a is None or b is None:
            continue
        if a == b:
            same += 1
        else:
            diff += 1
            if len(kept) < 4:
                kept.append((a, b, rows))
    total = same + diff
    print(f'可比 {total}：无差别 {same}，有差别 {diff}（{diff/max(total,1)*100:.1f}%）')
    for a, b, rows in kept:
        print(f'\n承重2 需 {a} 步；无限承重 {b} 步')
        print('\n'.join(rows))