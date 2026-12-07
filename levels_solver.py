# -*- coding: utf-8 -*-
"""
《薄冰》关卡求解器
规则：
  - 网格中 # 为岩石（不可通行、阻挡滑行），. 为冰格（承重 2），S 起点，T 目标。
  - 玩家选方向后沿直线滑行，直到下一格是岩石、边界或空洞（承重 0）。
  - 每进入一个冰格，该格承重 -1；承重降到 0 的格子在玩家离开后变为空洞。
  - 进入目标格即通关。
  - 玩家站在格子上不消耗承重。
输出：每关最少步数、最少步数下的解数量、总冰格数、预算与星级门槛。
"""
import sys
from collections import deque

DIRS = [('U', -1, 0), ('D', 1, 0), ('L', 0, -1), ('R', 0, 1)]


def parse(rows):
    cells = {}
    start = target = None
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
    assert start, '缺少起点'
    assert target, '缺少目标'
    return cells, start, target


def key(cells, pos):
    return (pos, tuple(sorted((k, v) for k, v in cells.items() if v != '#')))


def slide(cells, pos, d):
    """返回 (新位置, 新承重字典, 是否到达目标, 经过的格子列表)"""
    dr, dc = d
    new = dict(cells)
    r, c = pos
    passed = []
    while True:
        nr, nc = r + dr, c + dc
        cell = new.get((nr, nc))
        if cell is None or cell == '#' or cell == 0:
            break
        if cell == 'T':
            passed.append((nr, nc))
            return (nr, nc), new, True, passed
        # 冰格
        new[(nr, nc)] = cell - 1
        passed.append((nr, nc))
        r, c = nr, nc
    return (r, c), new, False, passed


def solve(rows, max_depth=20):
    cells, start, target = parse(rows)
    # BFS 逐层，返回最少步数与解数量
    frontier = [(start, cells)]
    seen = {key(cells, start)}
    depth = 0
    while frontier and depth < max_depth:
        depth += 1
        nxt = []
        wins = 0
        win_paths = []
        for pos, cs in frontier:
            for name, dr, dc in DIRS:
                npos, ncs, win, passed = slide(cs, pos, (dr, dc))
                if passed == [] or npos == pos:
                    # 完全被挡住，原地不动
                    continue
                if win:
                    wins += 1
                    win_paths.append(name)
                    continue
                k = key(ncs, npos)
                if k in seen:
                    continue
                seen.add(k)
                nxt.append((npos, ncs))
        if wins:
            return depth, wins, win_paths
        frontier = nxt
    return None, 0, []


def ice_count(rows):
    return sum(1 for row in rows for ch in row if ch in '.ST')


LEVELS = []


def add(name, rows, note=''):
    LEVELS.append({'name': name, 'rows': rows, 'note': note})


# ============ 12 关题库（初稿，按求解结果迭代） ============
add('01 第一步', [
    '#####',
    '#S.T#',
    '#####',
], '一次滑行即达')

add('02 拐弯', [
    '#####',
    '#S..#',
    '###.#',
    '##T.#',
    '#####',
], '两次滑行')

add('03 刹车', [
    '######',
    '#S...#',
    '#.##.#',
    '#..#.#',
    '##.#T#',
    '######',
], '需要人为造洞停车')

add('04 冰道', [
    '######',
    '#S..##',
    '#.#..#',
    '#..#.#',
    '##.T.#',
    '######',
], '长滑行与回程')

add('05 双叉', [
    '#######',
    '#S....#',
    '#.###.#',
    '#.....#',
    '#.###.#',
    '#..T..#',
    '#######',
], '环形结构')

add('06 窄门', [
    '######',
    '#S...#',
    '#.##.#',
    '#.#..#',
    '#.#.##',
    '#.T..#',
    '######',
], '通道复用')

add('07 石阵', [
    '#######',
    '#S#...#',
    '#.#.#.#',
    '#.#.#.#',
    '#...#T#',
    '#######',
], '岩石分割')

add('08 十字', [
    '#######',
    '##...#.',
    '#S.###.',
    '##...#.',
    '###.##.',
    '##..T#.',
    '#######',
], '十字路口')

add('09 夹缝', [
    '######',
    '#S..#.',
    '##.#.#',
    '#..#.#',
    '#.##.#',
    '#..T.#',
    '######',
], '窄缝滑行')

add('10 回廊', [
    '#######',
    '#S....#',
    '#.###.#',
    '#.#...#',
    '#.#.###',
    '#...T.#',
    '#######',
], '回廊折返')

add('11 双洞', [
    '#######',
    '#S#.#.#',
    '#.#.#.#',
    '#...#.#',
    '#.###.#',
    '#..T..#',
    '#######',
], '两处造洞')

add('12 终局', [
    '########',
    '#S.....#',
    '#.####.#',
    '#.#..#.#',
    '#.#.##.#',
    '#...T#.#',
    '########',
], '综合')


def main():
    print(f"{'关卡':<10}{'冰格':>5}{'最少步':>7}{'最优解数':>9}{'预算':>6}{'三星':>6}{'二星':>6}")
    rows_out = []
    for lv in LEVELS:
        rows = lv['rows']
        mn, cnt, paths = solve(rows)
        ice = ice_count(rows)
        if mn is None:
            print(f"{lv['name']:<10}{ice:>5}{'无解':>7}")
            continue
        budget = mn + max(2, round(mn * 0.5))
        star3, star2 = mn, mn + 1
        print(f"{lv['name']:<10}{ice:>5}{mn:>7}{cnt:>9}{budget:>6}{star3:>6}{star2:>6}")
        rows_out.append({
            'name': lv['name'], 'ice': ice, 'min': mn, 'solutions': cnt,
            'budget': budget, 'star3': star3, 'star2': star2, 'note': lv['note'],
            'paths': paths,
        })
    print()
    for r in rows_out:
        print(r['name'], '| 最少解:', r['paths'], '|', r['note'])
    total_ice = sum(r['ice'] for r in rows_out)
    total_min = sum(r['min'] for r in rows_out)
    print(f"\n合计冰格 {total_ice}，合计最少步 {total_min}，平均每关最少步 {total_min/len(rows_out):.2f}")


if __name__ == '__main__':
    main()