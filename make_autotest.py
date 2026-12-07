import io

src = io.open(r"D:\薄冰\试玩版\薄冰试玩版v2.html", encoding="utf-8").read()

# 只在测试副本里暴露内部函数
patched = src.replace("function settle(path){", "window.__slide = slide;\nwindow.__S = S;\nfunction settle(path){")
assert patched != src

def build(name, level, keys):
    seq = ",".join('"%s"' % k for k in keys)
    inject = """
var _st = window.setTimeout;
window.setTimeout = function(fn, ms){ return _st(fn, Math.min(ms || 0, 8)); };
function __play(seq){
  var i = 0;
  (function step(){
    if (i >= seq.length) return;
    if (window.__S.busy || window.__S.over){ _st(step, 16); return; }
    window.__slide(seq[i++]);
    _st(step, 16);
  })();
}
_st(function(){ startLevel(%d); __play([%s]); }, 20);
""" % (level, seq)
    out = patched.replace('renderMap();\nshow("vMap");', "renderMap();\nshow(\"vMap\");\n" + inject)
    assert out != patched
    io.open(r"D:\薄冰\试玩版\%s.html" % name, "w", encoding="utf-8").write(out)
    print("ok", name)

build("_auto_win", 0, ["r", "u"])
build("_auto_dead", 6, ["r"])
build("_auto_win3", 2, ["u", "r", "l", "d"])