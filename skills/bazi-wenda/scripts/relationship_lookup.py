"""按问题读取判断卡，核对可见干支。无网络、无存储、无自动断语。"""

import argparse
import re
import sys
from itertools import combinations
from pathlib import Path

import chart_facts as facts

ROOT = Path(__file__).resolve().parents[1] / "references" / "relationships"
BOOKS = {1: ("子平基础概要", "R"), 2: ("子平教材讲义第一级次", "S"), 3: ("子平教材讲义第二级次", "T")}
PAGES = re.compile(r"PDF ([\d–、]+) 页，印刷 ([\d–、]+) 页")
P31 = ("辛卯", "丙申", "戊申", "壬子")
# 只取 VOL.092 和 VOL.091 列出的配对与三支组合，出处分别见 W13–W15。
STEM_HE = ("甲己", "乙庚", "丙辛", "丁壬", "戊癸")
BRANCH_HE = ("子丑", "午未", "卯戌", "辰酉", "寅亥", "巳申")
CHONG = ("子午", "卯酉", "寅申", "巳亥", "辰戌", "丑未")
GROUPS = {"三合": ("申子辰水", "亥卯未木", "寅午戌火", "巳酉丑金"),
          "三会": ("亥子丑水", "寅卯辰木", "巳午未火", "申酉戌金")}
# B06 按日柱地支查，B25 只收本页列明的七干。不作应期判断。
PEACH = {"申子辰": "酉", "巳酉丑": "午", "寅午戌": "卯", "亥卯未": "子"}
PREFER = {"甲": "庚", "庚": "丁", "丁": "甲", "戊": "甲", "壬": "戊", "丙": "壬", "辛": "壬"}
# 《子平基础概要》印刷 30–31 页。孤辰、寡宿依年支，红艳依日干。
LONELY = {"亥子丑": "寅戌", "寅卯辰": "巳丑", "巳午未": "申辰", "申酉戌": "亥未"}
RED = dict(zip(facts.STEMS, "午午寅未辰辰戌酉子申"))
# 《子平教材讲义第一级次》印刷 271 页。每对日主共用两行干支，
# 官杀须逐日重定。保留「库」在下格的版面，不外推上格及忌、不忌栏。
# 日主、官杀用干、禄旺、绝、下格库、反克干
SPOUSE_TABLE = (
    ("甲乙", "庚辛", "申酉", "寅卯", "丑", "丙丁"),
    ("丙丁", "壬癸", "亥子", "巳午", "辰", "戊己"),
    ("戊己", "甲乙", "寅卯", "申酉", "未", "庚辛"),
    ("庚辛", "丙丁", "巳午", "亥子", "戌", "壬癸"),
    ("壬癸", "戊己", "巳午", "亥子", "戌", "甲乙"),
)


def spouse_checks(pairs):
    """仅按明确指定的传统表查出生盘，不从性别、称呼或同盘其他人推断取法。"""
    day = pairs[2][0]
    if day == facts.UNKNOWN:
        yield "日干待核，暂停查女命夫星表。"
        return
    _, stems, strong, weak, store, counter = next(row for row in SPOUSE_TABLE if day in row[0])
    for i, stem in enumerate(stems):
        seen = []
        for name, (visible, branch) in zip(facts.PILLAR_NAMES, pairs):
            if visible == stem:
                seen.append(name[0] + "干" + stem)
            if stem in facts.HIDDEN_STEMS.get(branch, ""):
                seen.append(name[0] + "支" + branch + "藏" + stem)
        location = "、".join(seen) or "已知字中未见"
        yield (f"《第一级次》印刷 271 页｜{day}日查{facts.stem_label(stem, day)}，"
               f"禄旺{strong[i]}、绝{weak[i]}｜原局{location}")
    yield (f"同表「库」下格列{store}，「反剋」按上述两行分别列{counter[0]}、{counter[1]}。"
           "表列值与本盘实际所见分开，不按本表推断婚否、人数或应期。")


def marker_checks(pairs, codes):
    """只对照本人的出生四柱。查到符号后，仍需人工核查卡片的其余前提。"""
    def locate(target):
        seen = [name[0] + "支" + target for name, pair in zip(facts.PILLAR_NAMES, pairs)
                if pair[1] == target]
        return "、".join(seen) or "已知支未见"

    year, day = pairs[0][1], pairs[2][0]
    if "R03" in codes:
        if year == facts.UNKNOWN:
            yield "R03 年支待核，暂停查孤辰、寡宿。"
        else:
            single, widow = next(v for group, v in LONELY.items() if year in group)
            yield (f"R03 年支{year}查孤辰{single}（{locate(single)}）、寡宿{widow}（{locate(widow)}）。"
                   "只记位置，不据此断婚否、婚龄或分离。")
    if "R04" in codes:
        if day == facts.UNKNOWN:
            yield "R04 日干待核，暂停查红艳。"
        else:
            target = RED[day]
            yield f"R04 日干{day}查红艳为{target}｜原局{locate(target)}。不能据此判定单恋或对方心意。"


def peach_checks(pairs, luck=None, years=()):
    day, hour = pairs[2][1], pairs[3][1]
    if day == facts.UNKNOWN:
        return ["B06 日支待核，桃花与外桃花均暂停，不以年支代替。"]
    target = next(value for keys, value in PEACH.items() if day in keys)
    positions = [name[0] + "支" + target for name, pair in zip(facts.PILLAR_NAMES, pairs)
                 if pair[1] == target]
    missing = [name[0] + "支" for name, pair in zip(facts.PILLAR_NAMES, pairs)
               if pair[1] == facts.UNKNOWN]
    natal = "、".join(positions) or "已知支未见"
    if missing:
        natal += "，" + "、".join(missing) + "待核"
    rows = [f"B06 《子平基础概要》日支{day}查桃花为{target}｜原局{natal}"]
    if day not in "子午卯酉" or (hour != facts.UNKNOWN and hour not in "子午卯酉"):
        outer = "已知日支或时支不符合"
    elif hour == facts.UNKNOWN:
        outer = "时支待核"
    else:
        outer = "日、时两支符合，勿重复计证"
    rows.append(f"B06 外桃花另查日支{day}与时支{hour}｜{outer}")
    matches = (["大运" + luck] if luck and luck[1] == target else [])
    matches.extend("流年" + year for year in years if year[1] == target)
    if matches:
        rows.append(f"B06 岁运同字{target}｜" + "、".join(matches) + "。仅列同字，不据此断相遇或心动。")
    return rows


def preference_check(pairs):
    day = pairs[2][0]
    if day == facts.UNKNOWN:
        return "B25 日干待核，暂停查日主喜忌。"
    if day not in PREFER:
        return f"B25 {day}日本表未定，不类推。"
    target = PREFER[day]
    positions = []
    for name, (stem, branch) in zip(facts.PILLAR_NAMES, pairs):
        if stem == target:
            positions.append(name[0] + "干" + stem)
        if target in facts.HIDDEN_STEMS.get(branch, ""):
            positions.append(name[0] + "支" + branch + "藏" + target)
    where = "、".join(positions) or "已知字中未见"
    return f"B25 {day}用{target}｜原局{where}。只查本人偏好，不推出心动年份。"


def paired(x, y, table):
    if facts.UNKNOWN in (x, y):
        return None
    return x + y in table or y + x in table


def compare(left, right, detailed=False):
    (name, a), (other, b) = left, right
    stem = paired(a[0], b[0], STEM_HE)
    branch = paired(a[1], b[1], BRANCH_HE)
    clash = paired(a[1], b[1], CHONG)
    parts = []
    for label, flag in (("干合", stem), ("支合", branch), ("支冲", clash)):
        if flag or detailed:
            parts.append(label + {True: "成立", False: "不成立", None: "待核"}[flag])
    if stem and branch:
        parts.append("双合成立")
    if parts:
        return f"{name}{a} 与 {other}{b}｜" + "、".join(parts)
    return ""


def relationships(pairs, luck=None, years=()):
    """逐层加入大运、独立流年。不把两个年份合在一起。"""
    original = list(zip(facts.PILLAR_NAMES, pairs))
    natal = {p[1] for p in pairs}
    result = []

    def record(rows, added=None):
        for left, right in combinations(rows, 2):
            if added and added != right:
                continue
            line = compare(left, right, detailed=left[0] == "日柱" and right[0] == "流年")
            if line:
                result.append(line)
        for trio in combinations(rows, 3):
            if added and added not in trio:
                continue
            branches = {p[1] for _, p in trio}
            for label, patterns in GROUPS.items():
                for pattern in patterns:
                    if branches == set(pattern[:3]):
                        origin = "、".join(k + p[1] if k != "流年" else k + p for k, p in trio)
                        reasons = [f"与{pair}六合共用两支" for pair in BRANCH_HE if set(pair) <= branches]
                        if added and branches <= natal:
                            reasons.append("原局三支已齐，此处为重见")
                        elif added and added[0] == "流年" and luck and branches <= natal | {luck[1]}:
                            reasons.append("原局与大运三支已齐，此处为重见")
                        elif sum(p[1] in branches for _, p in rows) > 3:
                            reasons.append("同支有多个来源")
                        caution = "（" + "，".join(reasons) + "，不重复计证）" if reasons else ""
                        result.append(f"{origin}｜{label}{pattern}三支齐见{caution}")

    record(original)
    if luck:
        original.append(("大运", luck))
        record(original, original[-1])
    for year in years:
        added = ("流年", year)
        record([*original, added], added)
    return result


def load_library(root=ROOT):
    cards, topics = {}, {}
    books = root.parent / "books"
    sources = [(root / "liang.md", "L"), (root / "podcast.md", "W")]
    sources.extend((books / name, "B") for name in ("basics.md", "level1.md", "level2.md"))
    sources.extend((books / f"love{i}.md", prefix) for i, (_, prefix) in BOOKS.items())
    for path, prefix in sources:
        source = path.read_text(encoding="utf-8")
        source = re.sub(r'(?m)^<a name="[brstlw]\d{2}"></a>\s*', '', source)
        for block in re.split(r"(?m)^## ", source)[1:]:
            code, _, body = block.split("\n### ", 1)[0].strip().partition(" ")
            if not re.fullmatch(prefix + r"\d{2}", code) or code in cards or not body:
                raise ValueError(f"判断卡编号异常或重复：{code}")
            cards[code] = body
    for index in (root / "workflow.md", books / "index.md", books / "love.md"):
        read_topics(index, topics, cards)
    return topics, cards


def page_numbers(value):
    """解析卡片中实录的离散页和连续页。不由 PDF 序号倒推书页。"""
    for item in value.split("、"):
        start, _, end = item.partition("–")
        yield from range(int(start), int(end or start) + 1)


def book_lookup(book, page=None, pdf_page=None):
    if book not in BOOKS:
        raise ValueError("回查页码请用 --book 1、2 或 3 指明书册")
    if page is not None and pdf_page is not None:
        raise ValueError("请单独传印刷页或 PDF 页")
    number = page if page is not None else pdf_page
    if number is not None and number < 1:
        raise ValueError("页码从 1 起算")
    title, prefix = BOOKS[book]
    _, cards = load_library()
    result = {}
    for code, body in cards.items():
        if code[0] not in ("B", prefix):
            continue
        source = next(line for line in body.splitlines() if line.startswith("- 出处　"))
        if f"《{title}》" not in source:
            continue
        if number is None or any(number in page_numbers(pdf if page is None else printed)
                                 for pdf, printed in PAGES.findall(source)):
            result[code] = body
    return result


def read_topics(index, topics, cards):
    old_count = len(topics)
    for line in index.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        fields = [s.strip() for s in line.strip("|").split("|")]
        if fields[0] == "主题" or fields[0].startswith("-"):
            continue
        if len(fields) != 4 or fields[0] in topics:
            raise ValueError(f"选卡表异常：{line}")
        ids = fields[2].split()
        if not ids or set(ids) - cards.keys():
            raise ValueError(f"缺少判断卡：{line}")
        topics[fields[0]] = (ids, fields[3])
    if len(topics) == old_count:
        raise ValueError(f"未找到选卡表：{index.name}")


def check_chart(raw, label):
    if len(raw) != 4:
        raise ValueError("按年、月、日、时传入四柱")
    pairs = tuple(facts.read_pair(label + k, v) for k, v in zip(facts.PILLAR_NAMES, raw))
    facts.check_derived_stem(pairs[0][0], pairs[1], "丙", "寅", label + "年月搭配待核")
    facts.check_derived_stem(pairs[2][0], pairs[3], "甲", "子", label + "日时搭配待核")
    return pairs


def lookup(focus=(), chart=None, peer=None, dayun=None, liunian=(), manual=()):
    topics, cards = load_library()
    if not focus and not manual:
        raise ValueError("请指定问题或卡号")
    if (peer or dayun or liunian) and not chart:
        raise ValueError("比较双方或岁运时，先提供本人四柱，缺柱填未知")
    report = {"facts": [], "relations": [], "checks": [], "notes": [], "examples": [], "cards": {}}
    notes, examples = report["notes"], report["examples"]
    selected = []
    for topic in focus:
        if topic not in topics:
            raise ValueError(f"未知主题：{topic}。可选 " + "、".join(topics))
        ids, rule = topics[topic]
        selected.extend(ids)
        notes.append(f"{topic}｜{rule}")

    a = check_chart(chart, "本人") if chart else None
    b = check_chart(peer, "另一方") if peer else None
    for who, pairs in (("本人", a), ("另一方", b)):
        if not pairs:
            continue
        for name, pair in zip(facts.PILLAR_NAMES, pairs):
            report["facts"].append(who + " " + facts.describe(name, pair, pairs[2][0]))
        if facts.UNKNOWN in pairs[3]:
            notes.append(who + "时柱不全，撤回依赖缺字的判断和年份。")
        if pairs[2][0] == facts.UNKNOWN:
            notes.append(who + "日干待核，暂停依赖十神和日主的解释。")
    if "合盘" in focus and (not b or all(pair == "？？" for pair in b)):
        notes.append("缺另一方资料，只能讨论已知的互动，无法完成双盘比较。")
        selected = [c for c in selected if c not in ("W05", "W06", "W13")]
    if not a and focus:
        notes.append("尚无命盘，返回的是查阅材料，不能落到个人。")
    luck = facts.read_pair("大运", dayun) if dayun else None
    years = [facts.read_pair("流年", y) for y in liunian]
    if luck:
        report["facts"].append("本人 " + facts.describe("大运", luck, a[2][0]))
    for year in years:
        report["facts"].append("本人 " + facts.describe("流年", year, a[2][0]))
    if years and (not luck or facts.UNKNOWN in luck):
        notes.append("大运未完整核实，只比较可确认的作用，不借用未知的运柱。")
    if years or luck:
        notes.append("岁运仅为输入值，须另核交运范围与年份归属，不用于另一方。")
        selected.extend(["B09", "B27"])
    for who, pairs, period, annual in (("本人", a, luck, years), ("另一方", b, None, ())):
        if not pairs:
            continue
        if "B06" in selected or "B06" in manual:
            report["checks"].extend(who + "｜" + s for s in peach_checks(pairs, period, annual))
        if "B25" in selected or "B25" in manual:
            report["checks"].append(who + "｜" + preference_check(pairs))
        report["checks"].extend(who + "｜" + row for row in marker_checks(pairs, set(selected) | set(manual)))
        if who == "本人" and "夫星表" in focus:
            report["checks"].extend(who + "｜" + row for row in spouse_checks(pairs))
    if "婚期" in focus and not years:
        notes.append("没有候选流年，不能排定婚期。")
    if a:
        links = report["relations"]
        links.extend("本人｜" + row for row in relationships(a, luck, years))
        if b:
            links.extend("另一方｜" + row for row in relationships(b))
            for i, label in enumerate(facts.PILLAR_NAMES):
                row = compare(("本人" + label, a[i]), ("另一方" + label, b[i]), detailed=i == 2)
                if row:
                    links.append("跨盘同柱位｜" + row)
        notes.append("配对栏仅核五合、六合、六冲和三支齐见（W13–W15）。空白不代表无其他作用，不据此论化或推定结果。")
        if any("三支齐见" in s for s in links):
            selected.extend(["W14", "B22"])
        if any("支冲成立" in s for s in links):
            selected.append("W15")
        if any("支冲成立" in s and "流年" in s for s in links):
            notes.append("L07 仅供查冲的落点，先核实是否与所问关系相关。")
            selected.append("L07")
        if any("双合成立" in s for s in links):
            selected.append("W13")

    # 只做材料定位，不把命例中的组合扩成全表或通用断语。
    if a and a[2][1] == "寅" and luck and luck[1] == "午" and "B06" in selected:
        selected.append("T13")
        notes.append("T13｜《第二级次》印刷 136 页是假设午运带入。B06《基础概要》印刷 32 页寅日查卯。")
    if a and a[:3] == ("己酉", "丁卯", "甲戌") and set(focus).intersection(
            ("原局", "桃花", "桃花冲合", "相遇", "发展", "合盘", "婚期", "正缘")):
        selected.extend(["S14", "W13"])
        notes.append("S14｜《第一级次》印刷 123 页。丁卯、甲戌只有卯戌合，年干己与日干甲另合。")
    if a and set(focus).intersection(("相遇", "婚期", "发展", "相处")):
        if a[2:] == ("丙辰", "丙申"):
            selected.extend(["L05", "B23", "T07", "T41"])
            examples.append("L05｜仅日时与 P27 相符。先核取星依据，拱子不可充作原局明支。")
            for year in years:
                if year[1] in "申子辰":
                    examples.append(f"L05｜{year} 的地支见于该例讨论的年份，需另核全盘。")
        if a == P31 and luck == "己亥":
            for year in years:
                if year[1] in "未丑":
                    selected.append("L06")
                    link = "原局年支卯、运支亥、年支未" if year[1] == "未" else "原局时支子、运支亥、年支丑。课例此处谈财"
                    examples.append(f"L06｜{year} 对读 P31 的{link}。")
    for code in [*selected, *manual]:
        if code not in cards:
            raise ValueError(f"无此判断卡：{code}")
        report["cards"][code] = cards[code]
    return report


def main():
    if sys.platform == "win32":
        for stream in (sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure") and not stream.isatty():
                stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--focus", nargs="+", default=[], help="选卡表中的一个或多个主题")
    parser.add_argument("--cards", nargs="+", default=[], help="直接回查卡号，不表示条件成立")
    parser.add_argument("--book", type=int, choices=BOOKS, help="按册查教材。1 基础概要，2 第一级次，3 第二级次")
    page_group = parser.add_mutually_exclusive_group()
    page_group.add_argument("--page", type=int, help="印刷页码，与 --book 一起使用")
    page_group.add_argument("--pdf-page", type=int, help="PDF 页码，与 --book 一起使用")
    parser.add_argument("--brief", action="store_true", help="卡片仅显示标题及出处")
    parser.add_argument("--chart", nargs=4, metavar="柱", help="本人年、月、日、时")
    parser.add_argument("--peer", nargs=4, metavar="柱", help="另一方年、月、日、时")
    parser.add_argument("--dayun", action="append", help="本人已核准的一步大运")
    parser.add_argument("--liunian", nargs="+", default=[], help="本人同一运内的候选流年")
    args = parser.parse_args()
    if args.dayun and len(args.dayun) > 1:
        parser.error("每次只传一步大运。交运年请按交运前后分别运行。")
    try:
        if any(x is not None for x in (args.book, args.page, args.pdf_page)):
            if any((args.focus, args.cards, args.chart, args.peer, args.dayun, args.liunian)):
                parser.error("按册或页码回查时请单独使用 --book，不与论盘条件混用。")
            selected = book_lookup(args.book, args.page, args.pdf_page)
            if not selected:
                print("当前卡片未引用此页。请核对版次和两种页码，不由此推断原书没有相关内容。")
                return
            result = {"cards": selected}
        else:
            result = lookup(args.focus, args.chart, args.peer, args.dayun[0] if args.dayun else None,
                            args.liunian, args.cards)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    for name, title in (("facts", "可见干支与十神"), ("checks", "教材查表与适用范围"),
                        ("relations", "配对位置与组合来源"),
                        ("notes", "使用范围"), ("examples", "待核课例")):
        if result.get(name):
            print("## " + title, *result[name], sep="\n")
    print("## 候选资料，逐卡核对条件。B、R、S、T 来自教材，L 和 W 依课程、节目笔记与机器转写。用法与边界为整理建议。")
    for code, body in result["cards"].items():
        if args.brief:
            body = body.splitlines()[0] + "\n" + next(line for line in body.splitlines() if line.startswith(("- 出处", "- **出处")))
        print(f"\n## {code} {body}")


if __name__ == "__main__":
    main()
