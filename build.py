# questions_src.py から questions.json と index.html を生成する
# 使い方: python -I build.py
import hashlib
import json
import os
import random
import re
import struct
import sys
import zlib

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from questions_src import Q, SRC  # noqa: E402


def load_extra():
    # 動画「基礎」「演習」から作った問題。questions_kiso_*.py / questions_enshu_*.py の変数 Q を読む
    import importlib
    import glob

    rows = []
    for prefix, label in (("questions_kiso_", "基礎動画"), ("questions_enshu_", "演習動画")):
        for path in sorted(glob.glob(os.path.join(here, prefix + "*.py"))):
            mod = importlib.import_module(os.path.splitext(os.path.basename(path))[0])
            rows += [(row, label) for row in mod.Q]
    return rows


def make_questions():
    out = []
    used = set()
    allq = [(row, SRC if row[0] <= 167 else "自作") for row in Q] + load_extra()
    for (i, cat, q, ans, wrong, exp, *rest), src in allq:
        assert i not in used, f"番号が重複しています: {i}"
        used.add(i)
        assert len(set(wrong)) == 3, f"誤答が重複しています: {q}"
        marked = [c for c in [ans] + wrong if "（" in c]
        assert marked != [ans], f"正解だけにかっこ書きがあります: {q}"
        assert len(wrong) == 3, f"誤答が3つではありません: {q}"
        assert ans not in wrong, f"正解が誤答に含まれています: {q}"
        choices = [ans] + wrong
        random.Random(i * 7919).shuffle(choices)  # 問題ごとに固定のシャッフル
        item = {"id": i, "cat": cat, "q": q, "c": choices, "a": choices.index(ans), "e": exp, "s": src}
        if rest:
            item.update(rest[0])  # code（プログラム）または tbl（表）
        out.append(item)
    return out


def make_png(path, size, bg=(37, 99, 235), fg=(255, 255, 255)):
    # 青地に白い「i」を描いた単色アイコン（外部ライブラリ不要）
    def px(x, y):
        s = size / 100
        stem = 40 * s <= x < 60 * s and 40 * s <= y < 78 * s
        dot = 40 * s <= x < 60 * s and 20 * s <= y < 34 * s
        return fg if stem or dot else bg

    raw = b""
    for y in range(size):
        raw += b"\x00" + b"".join(bytes(px(x, y)) for x in range(size))

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    qs = make_questions()
    with open(os.path.join(here, "questions.json"), "w", encoding="utf-8") as f:
        json.dump(qs, f, ensure_ascii=False, indent=1)
    with open(os.path.join(here, "template.html"), encoding="utf-8") as f:
        tpl = f.read()
    data = json.dumps(qs, ensure_ascii=False, separators=(",", ":"))
    html = tpl.replace("/*__QUESTIONS__*/[]", data)
    with open(os.path.join(here, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    # 内容が変わると sw.js の VERSION も自動で変わり、端末のキャッシュが更新される
    sw_path = os.path.join(here, "sw.js")
    with open(sw_path, encoding="utf-8") as f:
        sw = f.read()
    ver = "joho1-" + hashlib.sha256(html.encode("utf-8")).hexdigest()[:10]
    sw, n = re.subn(r'const VERSION = "[^"]*"', f'const VERSION = "{ver}"', sw)
    assert n == 1, "sw.js の VERSION が見つかりません"
    with open(sw_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(sw)
    for size in (180, 192, 512):
        make_png(os.path.join(here, f"icon-{size}.png"), size)
    cats = {}
    for q in qs:
        cats[q["cat"]] = cats.get(q["cat"], 0) + 1
    print(f"問題数: {len(qs)}")
    for k, v in cats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
