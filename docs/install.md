# 安装与使用

[项目首页](../README.md) · [试读一张卡](../skills/bazi-wenda/references/books/basics.md#b06) · [完整案例](case.md)

只想阅读时，打开[判断卡目录](cards.md)或[问答示范](../skills/bazi-wenda/references/relationships/examples.md)即可。要让 AI 按这个流程工作，请把实际项目文件放在它能读到的位置。

## 第一次用，直接打开项目

1. 在 GitHub 仓库首页选择 **Code → Download ZIP** 并解压。已有本地项目文件夹可以直接使用。
2. 用 Codex 打开包含 `README.md`、`skills`、`docs` 的那一层目录。
3. 在新对话中发送下面的示例。它只用虚构材料，无需提供真实个人信息。

```text
请读取 skills/bazi-wenda/SKILL.md，按它引用的感情工作流和判断卡回答。
我只知道日柱是甲寅，大运是庚午。身边有人介绍，我却很少想再见面。
寅日见午就是桃花吗？请分别说说能查到的字、对应书页和目前无法确定的部分。
```

检查回答能不能找到 [B06](../skills/bazi-wenda/references/books/basics.md#b06) 与 [T13](../skills/bazi-wenda/references/books/love3.md#t13)，能否把认识人的机会和自己的感受分开。可对照[逐步示范](case.md)。

## 想在其他 Codex 项目里使用

实际安装目录是 `skills/bazi-wenda/`，它包含 `SKILL.md`、`agents/`、`references/` 和 `scripts/`。整个目录要放在一起。可以在已打开项目的 Codex 对话里发出以下指令。

```text
把这个项目中的 skills/bazi-wenda 文件夹安装为我的个人 Codex 技能。
如果已有同名技能，先告诉我它的位置和差异，保留旧版，不要直接覆盖。
完成后检查 SKILL.md 和 references 下的教材、课程、播客卡是否齐全。
```

完成后新开对话，输入 `$bazi-wenda` 并写清问题。若未识别，先检查是否多套了一层同名目录。也可以继续使用上面的直接读取方式。

## 在其他 AI 对话中使用

如果平台支持导入 Agent Skills，按该平台的格式打包 `skills/bazi-wenda`。使用普通附件对话时，至少提供 `SKILL.md`、[工作流](../skills/bazi-wenda/references/relationships/workflow.md)和本次要查的卡片文件。模型只能用它能实际读到的材料。若附件数量受限，先从[总目录](cards.md)挑选一组相关文件，要求对方逐一标注依据。

<a name="cli"></a>

## 可选工具 · 在本机查卡

需要 Python 3.9 或更高版本，无需额外安装第三方包。在项目根目录执行下列命令。如果系统用 `python3` 或 `py` 启动解释器，替换命令开头的 `python` 即可。

**按卡号或按页查。** 第 2 册印刷 271 页与 PDF 第 135 页对照，两个页码参数分别运行。

```sh
python skills/bazi-wenda/scripts/relationship_lookup.py --cards B06 T13 W02
python skills/bazi-wenda/scripts/relationship_lookup.py --book 2 --page 271 --brief
python skills/bazi-wenda/scripts/relationship_lookup.py --book 2 --pdf-page 135 --brief
```

**按问题查。** `--chart` 后依次为年、月、日、时，缺柱填 `未知`。`--brief` 将每张卡简化为标题和出处，保留盘面核对与提示。去掉它可读完整内容。

```sh
python skills/bazi-wenda/scripts/relationship_lookup.py --focus 相遇 心动 --chart 未知 未知 甲寅 未知 --dayun 庚午 --brief
python skills/bazi-wenda/scripts/relationship_lookup.py --focus 合盘 --chart 未知 未知 甲子 未知 --peer 未知 未知 己丑 未知 --brief
```

**核对现成四柱。** 下面命令仅检查已给出的排盘。工具没有从生日换算历法的功能。

```sh
python skills/bazi-wenda/scripts/chart_facts.py 庚午 戊寅 甲子 丙寅
```

两项工具都在本地运行，不主动发起网络请求或写入咨询档案。终端可能保留命令历史，聊天平台也可能保留附件。尽量使用去标识的四柱，只分享与问题有关的内容。
