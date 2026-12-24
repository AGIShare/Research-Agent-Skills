---
name: citation-audit
description: "Match in-text citation keys to bibliography entries, find missing, uncited and ambiguous keys. 核查正文引用与文末条目的对应关系。"
---

# Citation audit · 引文核对

1. Extract one `citations` row per cited work per mention, including table notes. Record `at` as a locator, e.g. “p. 3 n. 2”. Split grouped references and expand verified numeric ranges. Omit years that are dates. Keep a separate list of undecipherable marks.
2. Build `references` independently from the bibliography. Assign each entry a unique `id` and a `key` using the same convention as the mentions. Prefer exact citekeys. For rendered documents use a consistent author–year form or numeric label, preserving suffixes like 2022a. Never infer a suffix from proximity.
3. Run the script. Matching trims, normalizes Unicode width and whitespace and folds case. Preserve source spellings in the input. Inspect collisions, including any case-sensitive keys. Report missing and ambiguous mentions by location, duplicate keys and unused references separately. A match checks internal correspondence only. Existence and support require separate source checks.

1. 逐处提取正文、脚注和图表注释中的引文，按单篇拆分并保留定位。核实连续编号后再展开，普通年份不算引文。无法辨认的标记单列。
2. 从文末独立录入条目，分配唯一 ID。优先沿用原引用键。仅有排版稿时统一采用作者年份或数字编号，保留同年后缀。勿猜测归属。
3. 脚本统一字符宽度、空白及大小写。复核归一化冲突，分别列出缺项、多义、重复键和未引用条目。匹配成功仅表明稿内对应，真实性与观点支持度需另查。

## Case · 示例

“Check the appendix and mark citations I should review.” In the fictional example, Chen 2021 points to two entries. Show both IDs and request disambiguation before editing.
“请检查附录里的引用。” 模拟稿中，陈 2021 同时命中两条，须列出候选 ID。王 2019 缺少文末条目，回到第 4 页复查。

## Local checks · 本地复核

Python 3.10+ · Standard library · 仅使用标准库。

```sh
python scripts/run.py example.json
python test_skill.py
```

Compare the JSON output with [expected.json](expected.json). For a new case, supply a separate UTF-8 file matching [example.json](example.json). 在技能目录运行，将示例路径替换为自备的 UTF-8 JSON 文件。
