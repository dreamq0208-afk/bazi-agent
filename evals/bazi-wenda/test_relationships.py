"""在仓库根目录运行 python -B evals/bazi-wenda/test_relationships.py。无外部依赖。"""

import re
import subprocess
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2] / "skills" / "bazi-wenda"
sys.path.insert(0, str(SKILL / "scripts"))
import relationship_lookup as rel

# P27、P31 是梁湘润课程中的两个教学例，分别对应 L05 与 L06。
P27 = ("丁酉", "癸卯", "丙辰", "丙申")
P31 = ("辛卯", "丙申", "戊申", "壬子")


def partial(day):
    return ("未知", "未知", day, "未知")


class Library(unittest.TestCase):
    def test_routes_and_provenance(self):
        topics, cards = rel.load_library()
        found = set()
        for topic in topics:
            data = {"chart": partial("甲子"), "peer": partial("己丑")} if topic == "合盘" else {}
            found.update(rel.lookup([topic], **data)["cards"])
        found.update(rel.lookup(["相遇"], P27, liunian=["戊申"])["cards"])
        found.update(rel.lookup(["相遇"], P31, dayun="己亥", liunian=["？未"])["cards"])
        found.update(rel.lookup(["复合"], partial("甲子"), liunian=["丙午"])["cards"])
        self.assertEqual(set(cards), found)
        counts = {"B": 29, "R": 49, "S": 56, "T": 42, "L": 9, "W": 15}
        expected = {f"{prefix}{n:02d}" for prefix, count in counts.items() for n in range(1, count + 1)}
        self.assertEqual(set(cards), expected)
        for code, body in cards.items():
            with self.subTest(code=code):
                self.assertIn("适用", body)
                self.assertIn("边界", body)
                if code[0] in "BRST":
                    self.assertEqual(re.findall(r"(?m)^- (\S+)　", body), ["出处", "书意", "适用", "边界"])
                    self.assertIn("关键词", body)
                    self.assertRegex(body, r"《子平[^》]+》PDF [\d–、]+ 页，印刷 [\d–、]+ 页")
                else:
                    sources = [line for line in body.splitlines() if line.startswith("- **出处**")]
                    self.assertEqual(len(sources), 1)
                    source = sources[0]
                    label = r"《子平概论全集》P\d+" if code[0] == "L" else r"《八万七千问》VOL\.\d{3}"
                    self.assertRegex(source, label + r"\s+\d{2}:[0-5]\d–\d{2}:[0-5]\d")
                    self.assertNotIn("://", source)
                    for start, end in re.findall(r"(\d{2}:\d{2})–(\d{2}:\d{2})", source):
                        self.assertLess(start, end, source)
                self.assertEqual(list(rel.lookup(manual=[code])["cards"]), [code])

    def test_book_page_ranges(self):
        _, cards = rel.load_library()
        for start, end, title, pdf_count, last_page in [
            (1, 10, "子平基础概要", 119, 234), (11, 20, "子平教材讲义第一级次", 168, 336),
            (21, 29, "子平教材讲义第二级次", 121, 240),
        ]:
            for i in range(start, end + 1):
                card = cards[f"B{i:02d}"]
                self.assertIn("《" + title + "》", card)
                for pdf, book in re.findall(r"PDF ([\d–、]+) 页，印刷 ([\d–、]+) 页", card):
                    for pages, limit in ((pdf, pdf_count), (book, last_page)):
                        numbers = list(map(int, re.findall(r"\d+", pages)))
                        self.assertEqual(numbers, sorted(numbers))
                        self.assertTrue(1 <= min(numbers) <= max(numbers) <= limit)

    def test_all_reviewed_pages_and_references(self):
        _, cards = rel.load_library()
        headings = {}
        for book, (title, prefix) in rel.BOOKS.items():
            total = {1: 119, 2: 168, 3: 121}[book]
            index = Path(__file__).parent / f"review{book}.md"
            rows = index.read_text(encoding="utf-8").splitlines()
            seen = []
            for line in rows:
                m = re.match(r"^\|\s*(\d+(?:–\d+)?)\s*\|(.+)\|([^|]*)\|\s*$", line)
                if m:
                    seen.extend(rel.page_numbers(m[1]))
                    self.assertTrue(m[2].strip(), line)
                    codes = re.findall(r"[BRSTLW]\d\d", m[3])
                    links = re.findall(r"\[([BRSTLW]\d\d)\]\(([^#)]+)#([a-z]\d\d)\)", m[3])
                    self.assertEqual(codes, [entry[0] for entry in links], line)
                    for code, href, anchor in links:
                        self.assertIn(code, cards, line)
                        self.assertEqual(anchor, code.lower(), line)
                        target = (index.parent / href).resolve()
                        self.assertTrue(target.is_relative_to(SKILL) and target.is_file(), href)
                        if target not in headings:
                            headings[target] = set(re.findall(r"(?m)^## ([BRSTLW]\d\d) ", target.read_text(encoding="utf-8")))
                        self.assertIn(code, headings[target], line)
            self.assertEqual(seen, list(range(1, total + 1)), index.name)
            all_refs = rel.book_lookup(book)
            additions = [k for k in cards if k[0] == prefix]
            self.assertTrue(additions)
            self.assertEqual(additions, [f"{prefix}{n:02d}" for n in range(1, len(additions) + 1)])
            self.assertTrue(set(additions) <= all_refs.keys())
            for code, card in all_refs.items():
                source = card.splitlines()[2]
                self.assertIn(f"《{title}》", source)
                self.assertNotIn("\n### ", card)
                for pdf, printed in rel.PAGES.findall(source):
                    scans = list(rel.page_numbers(pdf))
                    pages = list(rel.page_numbers(printed))
                    self.assertTrue(scans and pages, code)
                    self.assertEqual(scans, sorted(set(scans)), code)
                    self.assertEqual(pages, sorted(set(pages)), code)
                    self.assertTrue(1 <= min(scans) <= max(scans) <= total, code)
                    # 本批扫描件的实页对应。概要 PDF 95、96 重扫印刷 188–189。
                    def page_pair(p):
                        offset = {1: 4 if p >= 96 else 2, 2: 0, 3: 2}[book]
                        return {2*p-offset, 2*p-offset+1}
                    self.assertTrue(set(pages) <= set().union(*(page_pair(s) for s in scans)), (code, source))
                    self.assertTrue(all(page_pair(s).intersection(pages) for s in scans), (code, source))

    def test_reverse_page_index(self):
        self.assertTrue({"B06", "R07", "R09"} <= rel.book_lookup(1, page=67).keys())
        self.assertIn("R04", rel.book_lookup(1, pdf_page=16))
        self.assertNotIn("R04", rel.book_lookup(1, page=16))
        self.assertIn("B20", rel.book_lookup(2, page=52))
        self.assertIn("T13", rel.book_lookup(3, page=136))
        self.assertNotIn("T13", rel.book_lookup(2, page=136))
        self.assertEqual({}, rel.book_lookup(3, page=9999))
        for book, page, pdf in [(None, 2, None), (4, 1, None), (1, 0, None), (1, 2, 2)]:
            with self.assertRaises(ValueError):
                rel.book_lookup(book, page, pdf)

    def test_spouse_table_only_if_requested(self):
        _, cards = rel.load_library()
        self.assertIn("女命夫星表", cards["S46"])
        for i, day in enumerate("甲乙丙丁戊己庚辛壬癸"):
            chart = partial(day+"？")
            report = rel.lookup(["夫星表"], chart, peer=partial("甲子"))
            first, second, bottom = report["checks"]
            self.assertIn("七杀" if i % 2 == 0 else "正官", first)
            self.assertIn("正官" if i % 2 == 0 else "七杀", second)
            self.assertIn("禄旺"+"申申亥亥寅寅巳巳巳巳"[i], first)
            self.assertIn("绝"+"卯卯午午酉酉子子子子"[i], second)
            self.assertIn("下格列"+"丑丑辰辰未未戌戌戌戌"[i], bottom)
            self.assertFalse(any("另一方" in row for row in report["checks"]))
            self.assertFalse(rel.lookup(["原局"], chart)["checks"])
        missing = rel.lookup(["夫星表"], partial("？卯"))
        self.assertIn("日干待核", missing["checks"][0])
        self.assertIn("日支子藏癸", rel.lookup(["夫星表"], partial("丙子"))["checks"][1])

    def test_no_ancient_verse_in_ordinary_timing(self):
        for topic in ("相遇", "心动", "婚期", "合盘", "发展", "复合", "原局", "相处"):
            report = rel.lookup([topic], P27)
            self.assertFalse(set(report["cards"]) & {f"T{n}" for n in range(20, 40)})
        report = rel.lookup(["相遇", "心动"], P27)
        self.assertTrue({"T13", "T17", "S38", "B06", "W02", "L05"} <= report["cards"].keys())
        self.assertIn("T26", rel.lookup(["丙日古诀"])["cards"])
        self.assertIn("R49", rel.lookup(["食伤婚恋"])["cards"])

    def test_hypothesis_and_book_diagram(self):
        r = rel.lookup(["相遇", "心动"], partial("甲寅"), dayun="庚午")
        self.assertTrue(any("T13" in s and "假设" in s for s in r["notes"]))
        self.assertTrue(any("日支寅查桃花为卯" in s for s in r["checks"]))
        self.assertFalse(any("岁运同字" in s for s in r["checks"]))
        r = rel.lookup(["正缘"], ("己酉", "丁卯", "甲戌", "未知"))
        self.assertTrue({"S14", "W13"} <= r["cards"].keys())
        self.assertFalse(any("双合成立" in s for s in r["relations"]))
        self.assertTrue(any("丁卯 与 日柱甲戌" in s and "支合成立" in s for s in r["relations"]))
        self.assertNotIn("S14", rel.lookup(["正缘"], partial("甲戌"))["cards"])

    def test_named_commentator_chart(self):
        r = rel.lookup(["何重建命例"], ("己酉", "乙亥", "甲寅", "壬申"), liunian=["庚寅", "己亥"])
        matches = [s for s in r["relations"] if "双合成立" in s and "流年" in s]
        self.assertEqual(len(matches), 2)
        self.assertIn("月柱乙亥 与 流年庚寅", matches[0])
        self.assertIn("日柱甲寅 与 流年己亥", matches[1])
        self.assertTrue({"T14", "T15", "T16"} <= r["cards"].keys())

    def test_distinct_marker_tables(self):
        # 印刷 30、31 页逐行转录的目标，分别以年支及日干为准。
        for branch, one, two in zip("子丑寅卯辰巳午未申酉戌亥", "寅寅巳巳巳申申申亥亥亥寅", "戌戌丑丑丑辰辰辰未未未戌"):
            r = rel.lookup(manual=["R03"], chart=("？"+branch, "未知", "甲子", "未知"))
            self.assertIn("孤辰"+one, r["checks"][0])
            self.assertIn("寡宿"+two, r["checks"][0])
        for day, target in zip("甲乙丙丁戊己庚辛壬癸", "午午寅未辰辰戌酉子申"):
            r = rel.lookup(manual=["R04"], chart=partial(day+"？"))
            self.assertIn("红艳为"+target, r["checks"][0])
        r = rel.lookup(manual=["R03", "R04", "B06"], chart=partial("？寅"))
        self.assertIn("日支寅查桃花为卯", r["checks"][0])
        self.assertTrue(any("年支待核" in s for s in r["checks"]))
        self.assertTrue(any("日干待核" in s for s in r["checks"]))
        self.assertFalse(any("桃花为午" in s for s in r["checks"]))

    def test_day_branch_table(self):
        # 按原书自子至亥逐行对读，固定年支以排除误取年支。
        for day, target in zip("子丑寅卯辰巳午未申酉戌亥", "酉午卯子酉午卯子酉午卯子"):
            report = rel.lookup(["桃花"], ("甲子", "未知", "？" + day, "未知"))
            self.assertIn(f"日支{day}查桃花为{target}", report["checks"][0])
        for days, target in rel.PEACH.items():
            self.assertIn(days + "→" + target, report["cards"]["B06"])
        missing = rel.lookup(["桃花"], ("甲子", "未知", "甲？", "？酉"))
        self.assertEqual(len(missing["checks"]), 1)
        self.assertIn("日支待核", missing["checks"][0])

    def test_peach_positions_and_outer_are_separate(self):
        r = rel.lookup(["相遇"], ("未知", "未知", "甲子", "丁卯"), liunian=["辛酉", "戊申"])
        natal, outer, annual = r["checks"]
        self.assertIn("已知支未见", natal)
        self.assertIn("日、时两支符合", outer)
        self.assertIn("流年辛酉", annual)
        self.assertNotIn("戊申", annual)
        self.assertNotIn("流年", natal)
        self.assertIn("时支待核", rel.lookup(["桃花"], partial("甲子"))["checks"][1])
        self.assertIn("年支酉", rel.lookup(["桃花"], P27)["checks"][0])

    def test_preference_is_natal(self):
        for day in rel.facts.STEMS:
            r = rel.lookup(["心动"], partial(day + "？"), liunian=["壬辰"])
            row, = r["checks"]
            if day in "乙己癸":
                self.assertIn("本表未定", row)
            else:
                pair = day + "用" + rel.PREFER[day]
                self.assertIn(pair, row)
                self.assertIn(pair, r["cards"]["B25"])
                self.assertIn("已知字中未见", row)
            self.assertNotIn("壬辰", row)
        self.assertIn("时支申藏壬", rel.lookup(["心动"], P27)["checks"][0])
        self.assertIn("日干待核", rel.lookup(["心动"], partial("？子"))["checks"][0])

    def test_peer_checks_have_no_personal_periods(self):
        report = rel.lookup(["合盘", "桃花"], partial("甲子"), partial("乙丑"), "甲午", ["辛酉", "丙午"])
        self.assertTrue(any("另一方" in s and "桃花为午" in s for s in report["checks"]))
        self.assertFalse(any("另一方" in s and "岁运同字" in s for s in report["checks"]))
        self.assertTrue(any("本人" in s and "流年辛酉" in s for s in report["checks"]))

    def test_change_of_luck_and_shared_characters(self):
        first = rel.lookup(["相遇"], partial("甲子"), dayun="丙戌", liunian=["乙丑"])
        second = rel.lookup(["相遇"], partial("甲子"), dayun="丁亥", liunian=["乙丑"])
        self.assertFalse(any("亥子丑" in s for s in first["relations"]))
        self.assertTrue(any("亥子丑" in s and "子丑六合共用两支" in s for s in second["relations"]))
        self.assertTrue({"B09", "B22", "B27", "W14"} <= second["cards"].keys())

    def test_disputed_book_examples(self):
        _, cards = rel.load_library()
        self.assertIn("甲午", cards["B20"])
        self.assertIn("壬午", cards["B20"])
        with self.assertRaisesRegex(ValueError, "日时搭配"):
            rel.lookup(["问事"], ("己丑", "甲戌", "庚子", "甲午"))
        for day, other in (("甲", "辛"), ("丙", "癸")):
            self.assertIn("正官", rel.facts.stem_label(other, day))
            self.assertIn(day + "见" + other, cards["B24"])

    def test_existing_trio_is_not_new_evidence(self):
        result = rel.lookup(["流年"], ("辛亥", "？丑", "甲子", "？酉"), dayun="辛亥", liunian=["己丑"])
        trios = [s for s in result["relations"] if "亥子丑水" in s]
        self.assertEqual(len(trios), 4)
        self.assertTrue(all("原局三支已齐" in s for s in trios[1:]))
        result = rel.lookup(["流年"], ("辛亥", "未知", "甲子", "未知"), dayun="己丑", liunian=["辛亥"])
        self.assertTrue(any("原局与大运三支已齐" in s for s in result["relations"]))

    def test_cli_rejects_two_luck_cycles(self):
        p = subprocess.run([sys.executable, "-B", "-X", "utf8", rel.__file__, "--focus", "婚期",
                            "--chart", *partial("甲子"), "--dayun", "辛亥", "--dayun", "壬子",
                            "--liunian", "己丑"], capture_output=True, encoding="utf-8")
        self.assertEqual(p.returncode, 2)
        self.assertIn("交运前后分别运行", p.stderr)

    def test_book_topics_stay_on_subject(self):
        r = rel.lookup(["强弱", "取格"])
        self.assertEqual(set(r["cards"]), {"B03", "B04", "B12", "B21", "B22", "B24"})
        self.assertEqual([], r["checks"])
        self.assertTrue({"B23", "L05"} <= rel.lookup(["相遇"], P27)["cards"].keys())
        self.assertNotIn("B23", rel.lookup(["相遇"], partial("丙辰"))["cards"])

    def test_local_links(self):
        # Skill 和测试材料的引用应能在本地复查，外部链接仅允许音视频平台。
        root = SKILL.parents[1]
        for folder in (SKILL, Path(__file__).resolve().parent):
            for path in folder.rglob("*"):
                if not path.is_file():
                    continue
                self.assertNotIn(path.suffix.lower(), {".srt", ".vtt", ".pdf"}, path.name)
                if path.suffix.lower() not in {".md", ".yaml", ".py"}:
                    continue
                data = path.read_text(encoding="utf-8")
                self.assertNotRegex(data, r"(?i)(?:file:[/]|[a-z]:[\\/](?!/)|/(?:Users|home)/\w+)")
                for host in re.findall(r"(?i)https?://([^/\s)]+)", data):
                    self.assertIn(host.lower(), {"www.bilibili.com", "www.xiaoyuzhoufm.com"}, path.name)
                if path.suffix == ".md":
                    for link in re.findall(r"\]\(([^)]+)\)", data):
                        if "://" in link:
                            continue
                        target = (path.parent / link.split("#")[0]).resolve() if not link.startswith("#") else path
                        self.assertTrue(target.is_relative_to(root) and target.is_file(), link)

    def test_focus_switch(self):
        meeting = rel.lookup(["相遇", "心动"], P27, liunian=["戊申"])
        staying = rel.lookup(["相处"], P27)
        self.assertTrue({"L05", "W02", "W11"} <= meeting["cards"].keys())
        self.assertIn("W08", staying["cards"])
        self.assertNotIn("W01", staying["cards"])
        self.assertNotIn("W07", meeting["cards"])
        self.assertNotIn("W07", rel.lookup(["复合"])["cards"])

    def test_missing_hour_withdraws_case(self):
        for hour in ("未知", "？申", "丁酉"):
            r = rel.lookup(["相遇"], (*P27[:3], hour), liunian=["戊申"])
            self.assertNotIn("L05", r["cards"])
            self.assertEqual([], r["examples"])
            self.assertIn("癸（正官）", r["facts"][1])

    def test_bad_input(self):
        for data in ({"focus": ["算分"]}, {"manual": ["W99"]},
                     {"focus": ["合盘"], "peer": P31}, {"focus": ["婚期"], "liunian": ["癸未"]},
                     {"focus": ["相遇"], "chart": (*P27[:3], "甲申")},
                     {"focus": ["相遇"], "chart": ("丁酉", "乙卯", "丙辰", "丙申")},
                     {"focus": ["相遇"], "chart": P31, "dayun": "己子"}):
            with self.subTest(data=data), self.assertRaises(ValueError):
                rel.lookup(**data)

    def test_no_annual_mixing(self):
        for luck in ("未知", None, "戊戌"):
            r = rel.lookup(["婚期"], P31, dayun=luck, liunian=["？亥", "？未", "？丑"])
            self.assertNotIn("L06", r["cards"])
            self.assertFalse(any("亥卯未" in s or "亥子丑" in s for s in r["relations"]))

    def test_p31_provenance(self):
        r = rel.lookup(["婚期"], P31, dayun="己亥", liunian=["？未", "？丑"])
        self.assertIn("L06", r["cards"])
        self.assertEqual(len(r["examples"]), 2)
        for year, combo in (("未", "亥卯未"), ("丑", "亥子丑")):
            rows = [s for s in r["relations"] if combo in s]
            self.assertEqual(len(rows), 1)
            self.assertIn("流年？" + year, rows[0])
            self.assertIn("大运亥", rows[0])

    def test_cross_chart(self):
        for day, double in (("己丑", True), ("己未", False), ("乙丑", False), ("？丑", False)):
            r = rel.lookup(["合盘"], partial("甲子"), partial(day))
            rows = [s for s in r["relations"] if "跨盘" in s]
            self.assertEqual(len(rows), 1)
            self.assertEqual("双合成立" in rows[0], double)
            if day == "？丑":
                self.assertIn("干合待核", rows[0])

    def test_peer_cannot_complete_original(self):
        r = rel.lookup(["合盘"], P31, partial("己未"), "己亥")
        self.assertFalse(any("亥卯未" in s for s in r["relations"]))
        self.assertNotIn("W05", rel.lookup(["合盘"], P27)["cards"])

    def test_conflicting_interpretations(self):
        r = rel.lookup(["复合", "合盘"], partial("甲子"), partial("己丑"), liunian=["丙午"])
        self.assertTrue(any("跨盘" in s and "双合成立" in s for s in r["relations"]))
        self.assertTrue(any("流年丙午" in s and "支冲成立" in s for s in r["relations"]))
        self.assertFalse(any("另一方" in s and "流年" in s for s in r["relations"]))
        self.assertIn("W10", r["cards"])

    def test_lookup_tables_match_cards(self):
        _, cards = rel.load_library()
        for table, code in ((rel.STEM_HE, "W13"), (rel.BRANCH_HE, "W13"), (rel.CHONG, "W15")):
            for pair in table:
                self.assertIn(pair, cards[code])
                self.assertTrue(rel.paired(*pair[::-1], table))
            self.assertEqual(len(set("".join(table))), len(table) * 2)
        for group in rel.GROUPS.values():
            for pattern in group:
                self.assertIn(pattern, cards["W14"])

    def test_unknown_day_is_not_a_role(self):
        r = rel.lookup(["原局"], ("丁酉", "癸卯", "？辰", "未知"))
        self.assertFalse(any("正官" in s or "七杀" in s for s in r["facts"]))
        self.assertTrue(any("日干待核" in s for s in r["notes"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
