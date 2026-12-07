import io, json, re

src = io.open(r"D:\薄冰\试玩版\薄冰试玩版v2.html", encoding="utf-8").read()

hook = """
window.__T = {
  get S(){ return S; }, LEVELS: LEVELS, startLevel: startLevel,
  trace: trace, unlitCount: unlitCount
};
"""

test = r"""
/* ==== 临时自测（只在 _selftest.html 里） ==== */
function countUnlit(lit){
  var n = 0;
  for (var r = 0; r < S.rows; r++) for (var c = 0; c < S.cols; c++){
    if (S.grid[r][c] === "F" && !lit[r][c]) n++;
  }
  return n;
}
function maskOf(lit){
  var m = "";
  for (var r = 0; r < S.rows; r++) for (var c = 0; c < S.cols; c++){
    if (S.grid[r][c] === "F") m += lit[r][c] ? "1" : "0";
  }
  return m;
}
function bfsMin(){
  var S0 = window.__T.S;
  var lit0 = S0.lit.map(function(row){ return row.slice(); });
  var sx = S0.pos.c, sy = S0.pos.r;
  var seen = {}; seen[sx + "," + sy + "," + maskOf(lit0)] = 1;
  var q = [[sx, sy, lit0, 0]], head = 0;
  var D = [[1,0],[-1,0],[0,1],[0,-1]];
  while (head < q.length){
    var it = q[head++];
    S0.pos = { c: it[0], r: it[1] };
    S0.lit = it[2];
    for (var di = 0; di < 4; di++){
      var path = trace(it[0], it[1], D[di][0], D[di][1]);
      if (!path.length) continue;
      var nx = path[path.length - 1][0], ny = path[path.length - 1][1];
      var nl = it[2].map(function(row){ return row.slice(); });
      for (var p = 0; p < path.length; p++){
        if (S0.grid[path[p][1]][path[p][0]] === "F") nl[path[p][1]][path[p][0]] = true;
      }
      if (S0.grid[ny][nx] === "E" && countUnlit(nl) === 0) return it[3] + 1;
      var key = nx + "," + ny + "," + maskOf(nl);
      if (!seen[key]){ seen[key] = 1; q.push([nx, ny, nl, it[3] + 1]); }
    }
  }
  return -1;
}
var lines = [], okCount = 0;
for (var i = 0; i < LEVELS.length; i++){
  startLevel(i);
  var got = bfsMin();
  var good = (got === LEVELS[i].min);
  if (good) okCount++;
  lines.push(LEVELS[i].code + "  declared " + LEVELS[i].min + "  page " + got + (good ? "  OK" : "  MISMATCH"));
}
lines.push("MATCH " + okCount + "/" + LEVELS.length);
var pre = document.createElement("pre");
pre.style.cssText = "position:fixed;inset:0;z-index:99999;background:#fff;color:#111;font:16px/1.9 monospace;padding:24px;margin:0;white-space:pre";
pre.textContent = lines.join("\n");
document.body.appendChild(pre);
startLevel(0);
"""

out = src.replace("renderMap();\nshow(\"vMap\");", hook + test + "\nrenderMap();\nshow(\"vMap\");")
assert out != src, "injection point not found"
io.open(r"D:\薄冰\试玩版\_selftest.html", "w", encoding="utf-8").write(out)
print("written", len(out))