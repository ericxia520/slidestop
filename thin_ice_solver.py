# -*- coding: utf-8 -*-
"""
《薄冰》规则求解器 v2
动作：
  1) 滑动（U/D/L/R）：沿方向滑到岩石、边界或空洞前停下；每进入一个冰格承重 -1，降为 0 即成空洞。
  2) 凿冰（对上下左右相邻的一格，承重 1 或 2 均可）：该格立刻变空洞，消耗 1 次凿子。
到达火堆格即通关。凿子与滑动都计入步数预算。
"""
from collections import deque

DIRS = [('U', -1, 0), ('D', 1, 0), ('L', 0, -1), ('R', 0, 1)]


def parse(rows):
    cells, start, target = {}, None, None
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == '#':
                cells[(r, c)] = '#'
            elif ch == 'T':
                cells[(r, c)] = 'T'
                target = (r, c)
            else:
                cells[(r, c)] = 2
                if ch == 'S':
                    start = (r, c)
    if start is None or target is None:
        raise ValueError('关卡缺少 S 或 T')
    return cells, start, target


def state_key(cells, pos, chips):
    return (pos, chips, tuple(sorted((k, v) for k, v in cells.items() if v != '#')))


def slide_once(cells, pos, d):
    dr, dc = d
    new = dict(cells)
    r, c = pos
    moved = False
    while True:
        nr, nc = r + dr, c + dc
        cell = new.get((nr, nc))
        if cell is None or cell == '#' or cell == 0:
            break
        if cell == 'T':
            return (nr, nc), new, True, True
        new[(nr, nc)] = cell - 1
        r, c = nr, nc
        moved = True
    return (r, c), new, False, moved


def solve(rows, chips=0, max_depth=16, count_solutions=False):
    cells, start, target = parse(rows)
    if start == target:
        return 0, 1
    frontier = [(start, cells, chips)]
    seen = {state_key(cells, start, chips)}
    depth = 0
    while frontier and depth < max_depth:
        depth += 1
        nxt, wins = [], 0
        for pos, cs, ch in frontier:
            # 滑动
            for _, dr, dc in DIRS:
                npos, ncs, win, moved = slide_once(cs, pos, (dr, dc))
                if not moved and npos == pos:
                    continue
                if win:
                    wins += 1
                    continue
                k = state_key(ncs, npos, ch)
                if k in seen:
                    continue
                seen.add(k)
                nxt.append((npos, ncs, ch))
            # 凿冰
            if ch > 0:
                for _, dr, dc in DIRS:
                    t = (pos[0] + dr, pos[1] + dc)
                    v = cs.get(t)
                    if v is None or v in ('#', 'T', 0):
                        continue
                    ncs = dict(cs)
                    ncs[t] = 0
                    k = state_key(ncs, pos, ch - 1)
                    if k in seen:
                        continue
                    seen.add(k)
                    nxt.append((pos, ncs, ch - 1))
        if wins:
            return depth, wins
        frontier = nxt
    return None, 0


def render(rows):
    return '\n'.join(rows)


if __name__ == '__main__':
    demo = [
        '#######',
        '#S....#',
        '#.###.#',
        '#...T.#',
        '#######',
    ]
    print(render(demo))
    for ch in (0, 1):
        print(f'凿子 {ch}：最少步 {solve(demo, ch)}')