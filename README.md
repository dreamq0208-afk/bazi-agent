![八字问答 · 感情姻缘专题](assets/cover.svg)

# 八字问答 Agent

[先看案例](docs/case.md)　·　[浏览 200 张卡](docs/cards.md)　·　[知识来源](docs/sources.md)　·　[工作流](skills/bazi-wenda/references/relationships/workflow.md)　·　[安装与使用](docs/install.md)

**「明明一直有人介绍，为什么还是很少遇到自己喜欢的人？」**

一句「什么时候遇到」，可能在问有没有机会认识人，也可能在问自己为什么很少心动。这个中文 AI Skill 把两件事分开，按问题查找梁湘润的教材、课程和《八万七千问》的相关讨论，再回到当事人的原局与经历。读者可以沿着卡号复查每一步。

**3 册教材**　·　**408 个 PDF 页**　·　**200 张判断卡**　·　**61 个婚恋教材专题**

## 一次回答是怎样得出的

> **虚构提问**　我甲寅日，走庚午大运。有人介绍，可我很少心动。书上说寅日见午是桃花，我会遇到喜欢的人吗？
>
> **回答示范**　只凭这个「午」，还圈不出心动的时间。按日支表，寅日查到的是卯。另一本书把午放进假设里，用来演示大运怎样带来原局没有的字。你说平时已经有人介绍，我更想了解的是，上次你愿意再见一个人，是哪件小事打动了你？

| 查哪一步 | 对应的判断卡 | 这一步能回答什么 |
| --- | --- | --- |
| 核实查法 | [B06 · 日支查桃花](skills/bazi-wenda/references/books/basics.md#b06) | 《子平基础概要》印刷 32 页，寅日查卯 |
| 读懂例子 | [T13 · 大运带入的假设](skills/bazi-wenda/references/books/love3.md#t13) | 《第二级次》印刷 136 页，午在这里是举例 |
| 分清所问 | [W02 · 我会心动吗](skills/bazi-wenda/references/relationships/podcast.md#w02) | 《八万七千问》VOL.004，区分有人接近和本人被吸引 |

[逐步复现这次选卡](docs/case.md)　·　[再看四组婚恋问答](skills/bazi-wenda/references/relationships/examples.md)　·　[两则补充示范](skills/bazi-wenda/references/consultations.md)

## Agent 如何工作

![读入问题，核对原局，按问题选卡，比较岁运，回答与回查。条件变化时回到原局复核。](assets/architecture.svg)

[核心指令](skills/bazi-wenda/SKILL.md)规定如何读盘和追问。[感情工作流](skills/bazi-wenda/references/relationships/workflow.md)把相遇、心动、发展、合盘、婚期等问题分开处理。可选的 [Python 脚本](skills/bazi-wenda/scripts/relationship_lookup.py)核对干支、定位候选卡。对话模型逐条检查适用条件，资料不足时说明哪些结论要保留。

[看模块怎么配合](docs/architecture.md)　·　[按问题选卡](skills/bazi-wenda/references/books/love.md)　·　[查看实际测试](evals/bazi-wenda/relationships.md)

## 200 张判断卡从哪里来

每张卡都保留出处、适用条件和使用边界。教材卡可对照纸本和 PDF，两类音视频卡可按讲次、集号和时间段回查。用法、选卡顺序和示范回答由项目整理者编写。

| 卡组 | 资料 | 张数 | 可以查什么 |
| --- | --- | ---: | --- |
| [B01–B29](docs/cards.md#group-b) | 三册教材基础方法 | 29 | 十神、根气、取格、岁运 |
| [R01–R49](docs/cards.md#group-r) | 《子平基础概要》 | 49 | 神煞、亲属角色、十神落柱 |
| [S01–S56](docs/cards.md#group-s) | 《子平教材讲义第一级次》 | 56 | 配偶星、柱限、例题中的冲合 |
| [T01–T42](docs/cards.md#group-t) | 《子平教材讲义第二级次》 | 42 | 格局、夹拱、岁运、古诀与注解 |
| [L01–L09](docs/cards.md#group-l) | 梁湘润《子平概论全集》课程 | 9 | 课例怎样从原局谈到时间 |
| [W01–W15](docs/cards.md#group-w) | 《八万七千问》播客 | 15 | 感受、互动、关系进展与提问方式 |

[完整目录](docs/cards.md)　·　[版次与编写方法](docs/sources.md)　·　[三册逐页核查记录](evals/bazi-wenda/relationships.md)　·　[课程与播客方法对读](skills/bazi-wenda/references/methods.md)

## 想自己试一次

下载项目并解压，在 Codex 中打开项目文件夹。把下面这段发给它，第一次体验可以直接用虚构输入。

```text
请读取 skills/bazi-wenda/SKILL.md 并按其中的工作流回答。
我能确认甲寅日，正在走庚午大运。有人介绍，但很少有想再见的人。
寅日见午能说明我会心动吗？请给出卡号和原书页码，区分查表、举例和你自己的建议。
```

[安装到 Codex 或在其他对话中使用](docs/install.md)　·　[用 Python 按页码查卡](docs/install.md#cli)

## 阅读边界

本项目用于传统命理文化学习与问答方法研究。卡片记录资料中的说法，无法证明个人未来会发生某件事。课程和节目卡依据笔记与机器转写整理，未逐段回听原音。测试验证检索、输入处理和引用，不能衡量预测准确率。

本仓库只提供整理后的资料、示范和工具。示范对话均为虚构，部分结构取自注明来源的教材和课例。仓库不含个人八字档案、教材扫描件或课程与播客的原始转写。使用自己的排盘前，请遮去姓名、联系方式等无关信息。
