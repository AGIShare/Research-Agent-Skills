---
name: research-gap
description: "Map a screened corpus to predefined population–outcome cells and identify under-covered combinations with explicit limits. 按人群和结局评估文献覆盖，识别待核实的研究空白。"
---

# Research gap map · 研究空白识别

1. Define the corpus and `scope` with search date, sources, languages and selection rules. Before counting, list distinct `populations` and `outcomes` and set an integer `minimum` study count per cell (default 2). Exclude implausible pairs using `exclude`. Document reasons in your report.
2. Code only observed population–outcome pairs in `observations`. Reuse the same `study` ID across reports of one cohort. Keep the source locator `at`. Retain ambiguous cases for manual review separately. No implicit cross-product within studies.
3. Inspect empty and sparse cells against original papers. Test adjacent vocabulary, non-English sources, synonyms and updated databases. Propose a feasible study only after checking relevance and design. Report how the result changes with the threshold. Never claim global novelty from this sample.

1. 用 scope 说明检索日期、来源、语言与纳入标准。先指定人群和结局清单，预设各格最低研究数（默认为 2）。用 exclude 排除无意义的组合并解释原因。
2. 只录入文献中实际报告过的配对，同一队列的多份报告沿用同一 study 编号。保留出处 at，无法确定的配对另列待查。避免把文中所有人群和结局自行交叉。
3. 回看空格和稀疏格对应的文献，补查同义词、其他语种和更新数据库。比较不同阈值的影响，结合可行性提出研究问题。结论限于本次样本。

## Case · 示例

“Which outcomes need a follow-up search?” In the fictional corpus, no rural waiting-time study was coded. Search synonyms for access delays and verify whether urban studies included rural subsamples.
“还应补查哪些结局？” 模拟样本未覆盖乡村等待时间，可补查就医延迟等词，并检查城市样本是否包含乡村子组。

## Local checks · 本地复核

Python 3.10+ · Standard library · 仅使用标准库。

```sh
python scripts/run.py example.json
python test_skill.py
```

Compare the JSON output with [expected.json](expected.json). For a new case, supply a separate UTF-8 file matching [example.json](example.json). 在技能目录运行，将示例路径替换为自备的 UTF-8 JSON 文件。
