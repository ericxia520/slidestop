import io

src = io.open(r"D:\薄冰\试玩版\薄冰试玩版v2.html", encoding="utf-8").read()

for idx, name in ((0, "_shot_l1"), (6, "_shot_l7"), (13, "_shot_l14")):
    inject = "setTimeout(function(){ startLevel(%d); }, 30);" % idx
    out = src.replace('renderMap();\nshow("vMap");', "renderMap();\nshow(\"vMap\");\n" + inject)
    assert out != src
    io.open(r"D:\薄冰\试玩版\%s.html" % name, "w", encoding="utf-8").write(out)
    print("ok", name)