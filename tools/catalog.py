"""重建可点击的判断卡目录。默认只核对，--write 写入目录和卡片锚点。"""
import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = Path("skills/bazi-wenda/references")
PARTS = [
    ("B", "三册基础方法", 29, ["books/basics", "books/level1", "books/level2"]),
    ("R", "子平基础概要 · 婚恋", 49, ["books/love1"]),
    ("S", "子平教材讲义第一级次 · 婚恋", 56, ["books/love2"]),
    ("T", "子平教材讲义第二级次 · 婚恋", 42, ["books/love3"]),
    ("L", "梁湘润 · 子平概论全集", 9, ["relationships/liang"]),
    ("W", "八万七千问 · 对谈", 15, ["relationships/podcast"]),
]
HEADING = re.compile(r"^## ([BRSTLW]\d{2}) (.+)$", re.M)
ANCHOR = re.compile(r'^<a name="[brstlw]\d{2}"></a>\n\n?', re.M)


def main(write):
    changes = {}
    lines = ["# 判断卡总目录", "",
             "[项目首页](../README.md) · [按问题选卡](../skills/bazi-wenda/references/relationships/workflow.md) · [来源与编写方法](sources.md)", "",
             "点击标题可直达对应判断卡。用浏览器查找卡号或关键词，例如「桃花」「同柱」「复合」。卡号只用来定位，不能按命中数量推算概率。", "",
             "　·　".join(f"[{p}　{n} 张](#group-{p.lower()})" for p, _, n, _ in PARTS), ""]
    for prefix, label, count, sources in PARTS:
        lines += [f'<a name="group-{prefix.lower()}"></a>', "",
                  f"## {prefix} · {label}　{count} 张", "",
                  "| 编号 | 判断卡 | 出处速查 |", "| --- | --- | --- |"]
        codes = []
        for source in sources:
            rel = BASE / (source + ".md")
            file = ROOT / rel
            old = file.read_text(encoding="utf-8")
            clean = ANCHOR.sub("", old)
            updated = HEADING.sub(lambda m: f'<a name="{m[1].lower()}"></a>\n\n{m[0]}', clean)
            if updated != old:
                changes[file] = updated
            headings = list(HEADING.finditer(clean))
            for i, m in enumerate(headings):
                code, title = m.groups()
                codes.append(code)
                block = clean[m.end():headings[i+1].start() if i+1 < len(headings) else None]
                raw = next(line for line in block.splitlines() if line.startswith(("- 出处", "- **出处**")))
                if prefix in "BRST":
                    pages = re.findall(r"印刷 ([\d–、]+) 页", raw)
                    if not pages:
                        raise ValueError(code + " 缺少印刷页")
                    book = {"books/basics": "概要", "books/level1": "一级", "books/level2": "二级"}.get(source, "")
                    ref = (book + " " if book else "") + "印刷 " + "、".join(pages) + " 页"
                else:
                    nums = dict.fromkeys(re.findall(r"(?:P\d{2}|VOL\.\d{3})", raw))
                    if not nums:
                        raise ValueError(code + " 缺少讲次或期号")
                    ref = "、".join(nums)
                lines.append(f"| {code} | [{title}](../{rel.as_posix()}#{code.lower()}) | {ref} |")
        if codes != [f"{prefix}{i:02}" for i in range(1, count+1)]:
            raise ValueError(prefix + " 编号、顺序或数量异常")
        lines += ["", "[返回总目录](cards.md) · [按婚恋专题查找](../skills/bazi-wenda/references/books/love.md)", ""]
    target = ROOT / "docs/cards.md"
    catalog = "\n".join(lines)
    if not target.is_file() or target.read_text(encoding="utf-8") != catalog:
        changes[target] = catalog
    if changes and not write:
        raise SystemExit("目录或锚点待更新，请运行 python tools/catalog.py --write")
    for file, content in changes.items():
        with file.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)
    print(f"核对 {sum(row[2] for row in PARTS)} 张卡，更新 {len(changes)} 份文件。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="同步目录和卡片锚点")
    main(parser.parse_args().write)
