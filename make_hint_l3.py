import io, math

ROWS = [
    "#######",
    "#.#.#.#",
    "#.#...#",
    "#.F...#",
    "#.....#",
    "#.S...#",
    "#.#E..#",
    "###.#.#",
    "#######",
]
GW, GH = 7, 9
CELL = 21
BW, BH = GW * CELL, GH * CELL          # 147 x 189
PW, PH = 214, 268                      # 单格面板
PADX, PADY = 34, 38                    # 面板内棋盘偏移
COLS, ROWS_N = 3, 2
W = COLS * PW + 30
H = ROWS_N * PH + 190

def px(c): return PADX + c * CELL + CELL / 2
def py(r): return PADY + r * CELL + CELL / 2

def board_ops(ox, oy, pos, burnt, door_open, arrow):
    g = []
    for r in range(GH):
        for c in range(GW):
            x, y = ox + c * CELL, oy + r * CELL
            if ROWS[r][c] == "#":
                pts = []
                for i in range(7):
                    a = i / 7 * 2 * math.pi + (0.2 if (c + r) % 2 else 0)
                    rad = 8.4 + ((c * 5 + r * 7 + i * 3) % 3) - 1
                    pts.append((x + CELL / 2 + math.cos(a) * rad, y + CELL / 2 + math.sin(a) * rad * .95))
                d = "M %.1f %.1f " % pts[0] + " ".join("L %.1f %.1f" % p for p in pts[1:]) + " Z"
                g.append('<path d="%s" fill="#414e51" fill-opacity=".8" stroke="#2e3a3c" stroke-width="1.4" stroke-linejoin="round"/>' % d)
            else:
                g.append('<rect x="%d" y="%d" width="%d" height="%d" rx="2.5" fill="#cfe3ee" fill-opacity=".6" stroke="#7fa2b4" stroke-width=".8" stroke-opacity=".45"/>'
                         % (x + 1.5, y + 1.5, CELL - 3, CELL - 3))
    # 灯
    lx, ly = ox + 2 * CELL + CELL / 2, oy + 3 * CELL + CELL / 2
    if burnt:
        g.append('<circle cx="%.1f" cy="%.1f" r="6.5" fill="#252d2f" stroke="#161d1f" stroke-width="1.4"/>' % (lx, ly))
    else:
        g.append('<circle cx="%.1f" cy="%.1f" r="6.5" fill="#c2552b" fill-opacity=".25" stroke="#c2552b" stroke-width="1.6" stroke-dasharray="2.6 2.2"/>' % (lx, ly))
    # 门
    ex, ey = ox + 3 * CELL + CELL / 2, oy + 6 * CELL + CELL / 2
    if door_open:
        g.append('<path d="M %.1f %.1f l 0 -8" stroke="#a8401c" stroke-width="2" stroke-linecap="round"/>' % (ex, ey + 6))
        g.append('<circle cx="%.1f" cy="%.1f" r="6.5" fill="#e0873f" fill-opacity=".5" stroke="#a8401c" stroke-width="1.4"/>' % (ex, ey))
    else:
        g.append('<rect x="%.1f" y="%.1f" width="13" height="13" rx="2" fill="#8b9391" fill-opacity=".3" stroke="#2e3a3c" stroke-width="1.3"/>' % (ex - 6.5, ey - 6.5))
        g.append('<path d="M %.1f %.1f l 13 0" stroke="#2e3a3c" stroke-width="1.6" stroke-opacity=".55"/>' % (ex - 6.5, ey))
    # 玩家
    sx, sy = ox + pos[0] * CELL + CELL / 2, oy + pos[1] * CELL + CELL / 2
    g.append('<circle cx="%.1f" cy="%.1f" r="7" fill="#39464a" stroke="#222c2e" stroke-width="1.6"/>' % (sx, sy))
    g.append('<circle cx="%.1f" cy="%.1f" r="1.6" fill="#f6f0e3"/><circle cx="%.1f" cy="%.1f" r="1.6" fill="#f6f0e3"/>'
             % (sx - 2.4, sy - 1.6, sx + 2.4, sy - 1.6))
    # 本步箭头
    if arrow:
        dx, dy = arrow
        ax, ay = sx - dx * 13, sy - dy * 9
        bx, by = sx + dx * 13, sy + dy * 13
        g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#a8401c" stroke-width="2.2" stroke-linecap="round"/>' % (ax, ay, bx, by))
        nx, ny = -dy, dx
        g.append('<path d="M %.1f %.1f L %.1f %.1f L %.1f %.1f Z" fill="#a8401c"/>'
                 % (bx, by, bx - dx * 7 + nx * 4, by - dy * 7 + ny * 4, bx - dx * 7 - nx * 4, by - dy * 7 - ny * 4))
    return "\n".join(g)

PANELS = [
    ((2, 5), False, False, None, "起点", "站在左下角"),
    ((2, 3), True,  False, (0, -1), "① 上", "滑到底，落在灯上"),
    ((5, 3), True,  False, (1, 0),  "② 右", "贴着右墙停下"),
    ((3, 3), True,  False, (-1, 0), "③ 左", "灯已成炭，只能停在它左边"),
    ((3, 6), True,  True,  (0, 1),  "④ 下", "门开了，进到门里"),
]

ops = []
for i, (pos, burnt, door, arrow, cap, sub) in enumerate(PANELS):
    ox = 15 + (i % COLS) * PW + PADX
    oy = 96 + (i // COLS) * PH + PADY
    ops.append(board_ops(ox, oy, pos, burnt, door, arrow))
    tx = 15 + (i % COLS) * PW + PW / 2
    ty = oy + BH + 22
    ops.append('<text x="%.1f" y="%.1f" font-family="KaiTi,Kaiti SC,serif" font-size="15" fill="#2e3a3c" text-anchor="middle" letter-spacing="1">%s</text>' % (tx, ty, cap))
    ops.append('<text x="%.1f" y="%.1f" font-family="KaiTi,Kaiti SC,serif" font-size="11.5" fill="#7b8886" text-anchor="middle">%s</text>' % (tx, ty + 17, sub))

head = '<text x="24" y="40" font-family="KaiTi,Kaiti SC,serif" font-size="19" fill="#2e3a3c" letter-spacing="1">第 3 关《窄门》· 4 步走法</text>'
head2 = '<text x="24" y="64" font-family="KaiTi,Kaiti SC,serif" font-size="12.5" fill="#7b8886">虚线圆 = 还没点的灯　方块 = 关着的门</text>'
foot = '<text x="24" y="%d" font-family="KaiTi,Kaiti SC,serif" font-size="13" fill="#a8401c">上 ↑ · 右 → · 左 ← · 下 ↓　—— 第 3 步是关键：灯烧成炭，回不去，只能停在它左边一格</text>' % (H - 26)

svg = "\n".join(ops)
html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>第3关走法</title>
<style>html,body{margin:0;background:#f6f0e3}</style></head>
<body>
<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg">
<rect width="100%%" height="100%%" fill="#f6f0e3"/>
%s
%s
%s
%s
</svg>
</body></html>""" % (W, H, W, H, head, head2, svg, foot)

io.open(r"D:\薄冰\试玩版\_hint_l3.html", "w", encoding="utf-8").write(html)
print("ok", W, H)
