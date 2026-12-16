# Agent 的组成与工作流

[项目首页](../README.md) · [从头看一次问答](case.md) · [安装教程](install.md)

![三类资料、五步问答和条件变化后的复查过程](../assets/architecture.svg)

`bazi-agent` 是项目目录名。可以安装的 Skill 叫 `bazi-wenda`。对话模型负责理解问题、查阅资料和组织回答，Python 工具承担可以明确复算的部分。整个检索过程使用仓库里的文本，无需搭建数据库或服务。

## 一次提问经过哪些文件

| 顺序 | 入口 | 做什么 |
| --- | --- | --- |
| 01 | [SKILL.md](../skills/bazi-wenda/SKILL.md) | 读取用户这次给的排盘或四柱。核对年、月、日、时顺序，标出缺字和疑点 |
| 02 | [chart_facts.py](../skills/bazi-wenda/scripts/chart_facts.py) | 可选。核对干支，列出藏干、十神，提示年月、日时搭配异常 |
| 03 | [感情工作流](../skills/bazi-wenda/references/relationships/workflow.md) | 先分清相遇、心动、正缘、相处等十类来意。同一句问话可以选多个主题 |
| 04 | [教材基础](../skills/bazi-wenda/references/books/index.md) · [婚恋专题](../skills/bazi-wenda/references/books/love.md) | 用 14 个基础主题、61 个教材专题补查条件。与前面 10 个问题主题合计 85 个检索入口 |
| 05 | [relationship_lookup.py](../skills/bazi-wenda/scripts/relationship_lookup.py) | 可选。按主题、卡号或页码返回候选资料，对照本人、另一方、大运和各流年的字 |
| 06 | [梁湘润课程](../skills/bazi-wenda/references/relationships/liang.md) · [节目对谈](../skills/bazi-wenda/references/relationships/podcast.md) | 人或对话模型对照原例前提，区分叙述、盘面和推演，按当事人的情况作答 |
| 07 | [多轮问答示范](../skills/bazi-wenda/references/relationships/examples.md) | 输入有变化时重新检查依赖条件，只撤回受影响的判断 |

## 设计中最容易忽略的三件事

**一个字可以有几个名称。** 同一个字同时出现在两种说法里，只算一处线索。课例同时用了日柱和时柱，时辰不明就不能拿流年补位。

**时间要逐层比较。** 分清出生四柱已经有的字、当前大运增加的字、各候选年份新出现的字。不同年份分开读。跨交运点分段比较，不把两个流年的字拼成一组。

**答案要允许被纠正。** 先交代当事人讲过的事，再列核到的字、查到的卡和限制。如果对方已经明确表示拒绝，单方盘面不能抵消这个现实信息。

## 怎样检查和维护

在项目根目录运行以下命令，使用 Python 3.9 或更高版本的标准库。

```sh
python -B tools/catalog.py
python -B evals/bazi-wenda/test_relationships.py
```

[目录工具](../tools/catalog.py)默认只核对 200 张卡的编号、顺序、标题索引和锚点。改过卡片后可用 `python tools/catalog.py --write` 重新生成[总目录](cards.md)及链接锚点。若增减卡片，需同步更新组别定义、工作流选卡表、计数和测试。

[验证页](../evals/bazi-wenda/relationships.md)包含 29 项自动检查的运行方式及 18 道对话验证题。对话题供人工或模型另行回放，自动测试没有为真实关系给出预测准确率。
