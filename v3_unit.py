from v3_room import solve, make_room, landable, connected
import random

g = [list(s) for s in [
    "#######",
    "#S...E#",
    "#######",
]]
li = {(3,1): 0}
print("A one-lamp straight room, expect 1:", solve(g, li, 1, (1,1,0), False))
print("A with lamp_wall, expect 1:", solve(g, li, 1, (1,1,0), True))

# 2-lamp room
g2 = [list(s) for s in [
    "#########",
    "#S..F..E#",
    "#########",
]]
print("B no lamp_wall expect 1:", solve(g2, {(4,1):0}, 1, (1,1,0), False))

rng = random.Random(3)
g3 = make_room(rng, 7, 9, 8)
for r in g3: print("".join(r))
print("landable:", sorted(landable(g3, 7, 9)))