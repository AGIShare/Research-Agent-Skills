---
name: evidence-matrix
description: "Build a claim-by-source evidence table with exact quote checks, locators and competing evidence. 为研究观点整理带出处、逐字核对及反证的证据表。"
---

# Evidence matrix · 证据矩阵

1. Break the research question into independent `claims` with unique IDs. Extract short source passages into `sources` with one record per source ID and locator pair. Use stable bibliographic IDs and page, section or table coordinates. Preserve raw spelling. Keep locations distinct across editions.
2. Read surrounding context, population and study design. Enter an `evidence` row for each distinct observation. Classify the passage as `supports`, `challenges` or `unclear` for that claim. Preserve caveats. Record a short verbatim quote, never a translation in the quote field.
3. Review `flagged` rows against page images or the original source. The script only checks exact substring presence at the specified location. It cannot authenticate the passage or classify meaning. Summarize contrasting results by design and population. Source counts measure coverage only.

1. 将问题拆成独立观点，分配唯一 ID。按文献 ID 和页码、章节或表格坐标录入原文片段，同一位置合并为一条。区分不同版本。
2. 通读上下文，核对研究对象和设计。为每条观察记录原文短引，并人工标注支持、质疑或不明确。另列限制条件，不能把译文填入原句字段。
3. 对照原页复查异常行。程序只校验指定位置是否含逐字引文。来源真伪与语义均需人工判断。解释分歧时关注样本与设计，文献数量仅表示覆盖范围。

## Case · 示例

“Do both studies report less waiting?” Compare the two fictional sites. Study A reports a decline and B reports an increase. A third quotation fails the literal check and must stay outside the verified excerpts.
“两个站点等待时间都缩短了吗？” 模拟研究 A 与 B 方向相反。第三条引文和原文数字不一致，复核前单列。

## Local checks · 本地复核

Python 3.10+ · Standard library · 仅使用标准库。

```sh
python scripts/run.py example.json
python test_skill.py
```

Compare the JSON output with [expected.json](expected.json). For a new case, supply a separate UTF-8 file matching [example.json](example.json). 在技能目录运行，将示例路径替换为自备的 UTF-8 JSON 文件。
