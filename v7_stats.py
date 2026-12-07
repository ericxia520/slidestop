import random, collections
from ice import sample, metrics, render, make_room, landable

def collect(lamp_wall, n, seed):
    rng = random.Random(seed)
    out = []
    tries = 0
    while len(out) < n and tries < n * 60:
        tries += 1
        W, H = rng.choice([(7, 9), (9, 9), (7, 7)])
        s = sample(rng, W, H, rng.choice([5, 7, 9, 11]), rng.choice([1, 2, 2, 3]), lamp_wall)
        if not s:
            continue
        m = metrics(s["g"], s["li"], s["full"], s["S"], lamp_wall)
        if not m or m["min"] < 4:
            continue
        s.update(m)
        out.append(s)
    return out

for lw in (False, True):
    lv = collect(lw, 120, 20261206 if not lw else 20261207)
    ms = [x["min"] for x in lv]
    print("lamp_wall=%-5s n=%d  min avg %.1f max %d" % (lw, len(lv), sum(ms)/len(lv), max(ms)))
    # 按 min 分桶看思考成本
    buckets = collections.defaultdict(list)
    for x in lv:
        buckets[x["min"] // 3].append(x)
    for k in sorted(buckets):
        grp = buckets[k]
        print("   min %2d-%2d: n=%3d  每步错路 %.1f  单解步占比 %.0f%%" % (
            k*3, k*3+2, len(grp),
            sum(g["bad_per_step"] for g in grp)/len(grp),
            100*sum(g["forced"] for g in grp)/len(grp)))