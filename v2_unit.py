from v2_probe import solve_from

# 手工地图: 一行走廊, S 在左, F 中间, E 右
g = [
    "#####",
    "#S.F#",
    "#####",
]
# 需要 E 在末尾: 改成 6 宽
g = [
    "######",
    "#S..E#",
    "######",
]
li = {}; full = 0
print("no lamp, should be 1 step:", solve_from(g, li, 0, (1, 1, 0)))

g2 = [
    "#######",
    "#S.F.E#",
    "#######",
]
li2 = {(3,1):0}; full2 = 1
print("with lamp, should be 1 (slide right lights F, passes, hits E):", solve_from(g2, li2, full2, (1,1,0)))

# 灯变墙后不能再穿过
g3 = [
    "#########",
    "#S.F...E#",
    "#########",
]
print("lamp wall blocks return trip:", solve_from(g3, li2, full2, (1,1,0)))