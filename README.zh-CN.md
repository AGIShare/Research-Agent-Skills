# Research Agent Skills · 科研智能体技能库

[English](README.md) · 简体中文 · [MIT](LICENSE)

从核查论文原句到解释能源排放变化，10 个独立技能，每个都有双语操作说明、可运行脚本、示例和预期输出。用 Python 3.10 以上版本即可离线跑完示例，无需模型密钥或 Stata。

```sh
git clone https://github.com/AGIShare/Research-Agent-Skills.git
cd Research-Agent-Skills
python skills/carbon-lmdi/scripts/run.py skills/carbon-lmdi/example.json
python verify.py
```

## 案例 · 产出增长，为什么排放下降？

示例地区的不变价产出从 100 增至 125，能耗从 40 增至 42 TJ，排放从 2,000 降至 1,750 吨 CO₂。把下列请求交给能读取本地文件的智能体。

> 请读取 skills/carbon-lmdi/SKILL.md，用示例分解排放变化，核对残差并解释哪两项抵消了产出增加的影响。说明哪些结论还需要因果证据。

| 贡献（吨 CO₂） | 产出 | 能耗强度 | 能源碳强度 | 合计 |
|---|---:|---:|---:|---:|
| 2020 → 2025 | +417.77 | −326.43 | −341.35 | −250.00 |

各项单独取整，按未舍入值求和。该恒等式分解无法估计政策的因果效应。燃烧排放仅是盘查的一部分，不能单独证明碳中和。

## 选择技能

| Skill | 用途 | 案例 |
|---|---|---|
| [pdf-sentence-extractor](skills/pdf-sentence-extractor/SKILL.md) | 跨页引文定位与空白页提示 | [输入](skills/pdf-sentence-extractor/example.json) → [结果](skills/pdf-sentence-extractor/expected.json) |
| [citation-audit](skills/citation-audit/SKILL.md) | 匹配引文与参考文献，标记重名 | [输入](skills/citation-audit/example.json) → [结果](skills/citation-audit/expected.json) |
| [evidence-matrix](skills/evidence-matrix/SKILL.md) | 核对逐字引文，整理支持和相反证据 | [输入](skills/evidence-matrix/example.json) → [结果](skills/evidence-matrix/expected.json) |
| [research-gap](skills/research-gap/SKILL.md) | 标记给定样本文献里的覆盖空白 | [输入](skills/research-gap/example.json) → [结果](skills/research-gap/expected.json) |
| [energy-carbon-inventory](skills/energy-carbon-inventory/SKILL.md) | 按燃料核算燃烧排放和占比 | [输入](skills/energy-carbon-inventory/example.json) → [结果](skills/energy-carbon-inventory/expected.json) |
| [carbon-lmdi](skills/carbon-lmdi/SKILL.md) | 分解经济规模、能耗强度、单位能耗排放 | [输入](skills/carbon-lmdi/example.json) → [结果](skills/carbon-lmdi/expected.json) |
| [regression-audit](skills/regression-audit/SKILL.md) | 按模型核对估计值、标准误、星号和样本量 | [输入](skills/regression-audit/example.json) → [结果](skills/regression-audit/expected.json) |
| [coefficient-plot](skills/coefficient-plot/SKILL.md) | 按实际置信区间绘制可编辑 SVG | [输入](skills/coefficient-plot/example.json) → [结果](skills/coefficient-plot/expected.json) |
| [replication-preflight](skills/replication-preflight/SKILL.md) | 静态检查 Stata 复现包的路径、依赖和随机种子 | [输入](skills/replication-preflight/example.json) → [结果](skills/replication-preflight/expected.json) |
| [reviewer-response](skills/reviewer-response/SKILL.md) | 核对审稿回复与修订证据 | [输入](skills/reviewer-response/example.json) → [结果](skills/reviewer-response/expected.json) |

## 案例 · 碳价回归结果核查

> 按 regression-audit 的示例复核 M1。说明哪些单元格应回查，再用 coefficient-plot 的独立示例绘制两种模型的区间。

demo-07 的 p 值为 0.078，按示例表注应为一颗星，原表写了三颗星。原始样本量为 178，报告值为 180。下图使用独立模拟数据。

![两种模型的碳价回归系数与区间](figure.svg)

## 接入与边界

将所需技能的整个子目录复制到客户端的技能目录，保留 scripts 和示例。也可直接让智能体读取选定的 SKILL.md。若在同级目录检出了 [技能管理器](https://github.com/AGIShare/Agent-Skills-Manager)，先用下面的命令预览，确认目录后再追加 --apply。

```sh
node ../Agent-Skills-Manager/cli.mjs sync --from skills --to @codex
```

直接读取 PDF 可选安装 PyMuPDF。扫描件需另做 OCR 并人工核对。text 保留原始片段，display_text 会尝试补跨页英文空格。引文匹配不验证文献真伪。回归核查使用整理后的 JSON，原始运行可由 [Stata 工作台](https://github.com/AGIShare/dsh-stata-workbench) 获取。所有案例均为模拟，分享前请去除研究资料中的敏感信息。

方法参考 · [JRC, LMDI](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC115210/kjna29665enn.pdf#page=10) · [AEA, Stata dependencies](https://aeadataeditor.github.io/aea-de-guidance/preparing-replication-package-step3)
