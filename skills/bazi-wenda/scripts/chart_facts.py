"""核对转录的四柱及可选岁运，列出以日干为准的十神。"""

import argparse


STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
UNKNOWN = "？"
PILLAR_NAMES = ("年柱", "月柱", "日柱", "时柱")
HIDDEN_STEMS = {
    "子": "癸", "丑": "己癸辛", "寅": "甲丙戊", "卯": "乙",
    "辰": "戊乙癸", "巳": "丙戊庚", "午": "丁己", "未": "己丁乙",
    "申": "庚壬戊", "酉": "辛", "戌": "戊辛丁", "亥": "壬甲",
}
# 五行按木火土金水排列，依次为同我、我生、我克、克我、生我。
GOD_PAIRS = (
    ("比肩", "劫财"), ("食神", "伤官"), ("偏财", "正财"),
    ("七杀", "正官"), ("偏印", "正印"),
)


def read_pair(label, value):
    pair = value.strip().replace("?", UNKNOWN)
    if pair in ("未知", UNKNOWN):
        return UNKNOWN * 2
    if len(pair) != 2 or pair[0] not in STEMS + UNKNOWN or pair[1] not in BRANCHES + UNKNOWN:
        raise ValueError(f"{label}「{value}」请按一干一支填写，缺字用「？」。")
    stem, branch = pair
    if UNKNOWN not in pair and STEMS.index(stem) % 2 != BRANCHES.index(branch) % 2:
        raise ValueError(f"{label}「{pair}」干支阴阳不配，请回看该栏。")
    return pair


def check_derived_stem(source_stem, target_pair, first_stem, first_branch, message):
    """按起始地支顺推月干或时干，仅核可见的部分。"""
    if source_stem == UNKNOWN or UNKNOWN in target_pair:
        return
    start = (STEMS.index(source_stem) % 5 * 2 + STEMS.index(first_stem)) % 10
    offset = (BRANCHES.index(target_pair[1]) - BRANCHES.index(first_branch)) % 12
    if target_pair[0] != STEMS[(start + offset) % 10]:
        raise ValueError(message)


def stem_label(stem, day_stem):
    if stem == UNKNOWN:
        return "待确认"
    if day_stem == UNKNOWN:
        return f"{stem}（日干待确认）"
    day_index, other_index = STEMS.index(day_stem), STEMS.index(stem)
    element_delta = (other_index // 2 - day_index // 2) % 5
    polarity_delta = (other_index - day_index) % 2
    return f"{stem}（{GOD_PAIRS[element_delta][polarity_delta]}）"


def describe(label, pair, day_stem):
    stem, branch = pair
    visible = stem_label(stem, day_stem)
    if label == "日柱" and stem != UNKNOWN:
        visible = f"{stem}（日主）"
    hidden = "地支待确认"
    if branch != UNKNOWN:
        hidden = branch + "藏" + "、".join(stem_label(s, day_stem) for s in HIDDEN_STEMS[branch])
    return f"{label} {pair}｜天干 {visible}｜{hidden}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pillars", nargs=4, metavar="柱", help="年、月、日、时，缺整柱填「未知」")
    parser.add_argument("--dayun", help="已知大运干支")
    parser.add_argument("--liunian", help="已知流年干支")
    args = parser.parse_args()
    try:
        chart = {label: read_pair(label, value) for label, value in zip(PILLAR_NAMES, args.pillars)}
        day_stem = chart["日柱"][0]
        check_derived_stem(
            chart["年柱"][0], chart["月柱"], "丙", "寅",
            "年干与月柱不合常用五虎遁，请核对年月两栏及交节口径。",
        )
        check_derived_stem(
            day_stem, chart["时柱"], "甲", "子",
            "日干与时柱不合常用五鼠遁，请核对日时两栏及换日口径。",
        )
        for label, value in (("大运", args.dayun), ("流年", args.liunian)):
            if value is not None:
                chart[label] = read_pair(label, value)
    except ValueError as exc:
        parser.error(str(exc))

    for label, pair in chart.items():
        print(describe(label, pair, day_stem))


if __name__ == "__main__":
    main()
