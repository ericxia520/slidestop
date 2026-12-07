import random, json, sys
from ice import sample, metrics, render

TARGETS = [2, 3, 4, 5, 6, 7, 8, 10, 12, 13, 14, 15, 16, 18, 20]

def nlamp_for(t):
    if t <= 4: return 1
    if t <= 9: return 2
    return 3

def collect(seed=99, want=4000):
    rng = random.Random(seed)
    pool = []
    tries = 0
    while len(pool) < want and tries < want * 40:
        tries += 1
        W, H = rng.choice([(7, 9), (7, 9), (7, 9), (9, 9)])
        nl = rng.choice([1, 2, 2, 3, 3])
        s = sample(rng, W, H, rng.choice([5, 6, 7, 8, 9, 10]), nl, True)
        if not s:
            continue
        m = metrics(s["g"], s["li"], s["full"], s["S"], True)
        if not m or m["min"] < 2:
            continue
        s.update(m)
        s.pop("li", None)
        pool.append(s)
    return pool

def usable(s):
    # 起点周围不能有灯紧贴，避免开局就点亮
    S = s["S"]
    for p in s["lamps"]:
        if abs(p[0]-S[0]) + abs(p[1]-S[1]) <= 1:
            return False
    return True

def main():
    pool = collect()
    print("pool", len(pool))
    pool = [s for s in pool if usable(s)]
    print("usable", len(pool))
    by_min = {}
    for s in pool:
        by_min.setdefault(s["min"], []).append(s)
    print("mins available:", sorted(by_min)[:30])

    chosen = []
    used = set()
    for t in TARGETS:
        want_nl = nlamp_for(t)
        best = None
        for cand_min in (t, t-1, t+1, t+2, t-2):
            for s in by_min.get(cand_min, []):
                key = tuple(render(s))
                if key in used:
                    continue
                score = 0
                if s["nlamp"] == want_nl: score += 3
                score += min(3, s["bad_per_step"])
                if s["min"] == t: score += 3
                if best is None or score > best[0]:
                    best = (score, s, key)
            if best and best[0] >= 6:
                break
        if best:
            chosen.append(best[1])
            used.add(best[2])
        else:
            print("no level for", t)

    out = []
    for i, s in enumerate(chosen, 1):
        rows = render(s)
        mn = s["min"]
        out.append({"id": i, "rows": rows, "lamps": len(s["lamps"]), "min": mn,
                    "star3": mn, "star2": mn+1, "star1": mn+3,
                    "bad_per_step": round(s["bad_per_step"], 2)})
    with open("levels_v2.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    for lv in out:
        print("\n# %02d  min=%d  lamps=%d  bad/step=%.1f" % (lv["id"], lv["min"], lv["lamps"], lv["bad_per_step"]))
        for r in lv["rows"]:
            print("   " + r)

if __name__ == "__main__":
    main()