# Research Agent Skills

English · [简体中文](README.zh-CN.md) · [MIT](LICENSE)

11 bilingual skills for tracing evidence, assessing product footprints, studying energy emissions and checking empirical results. Run every example offline with Python 3.10+ and the standard library. No model key or Stata license is needed for the examples.

```sh
git clone https://github.com/AGIShare/Research-Agent-Skills.git
cd Research-Agent-Skills
python skills/life-cycle-assessment/scripts/run.py skills/life-cycle-assessment/example.json
python skills/carbon-lmdi/scripts/run.py skills/carbon-lmdi/example.json
python verify.py
```

## Case study · How much carbon is in a delivered kWh?

Use [life-cycle-assessment](skills/life-cycle-assessment/SKILL.md) to compare a rooftop solar system across materials, manufacturing, distribution, use and end of life. The fictional inventory totals 900 kg CO₂e over 30,000 kWh of net AC delivery. Materials contribute 44.4% of the footprint.

| Independent scenarios | Climate (g CO₂e/kWh) | Acidification (g SO₂e/kWh) |
|---|---:|---:|
| Baseline | 30 | 0.12 |
| Halve the manufacturing electricity climate factor | 25 | 0.12 |
| Deliver 20% less energy with unchanged inputs | 37.5 | 0.15 |

Only the first alternative reduces total emissions. Lower output increases the footprint per kWh. Replace the synthetic activity data and factors with documented sources for a screening study.

## Case study · Why did emissions fall while output rose?

In the synthetic region, real output rises from 100 to 125 and energy use from 40 to 42 TJ, while CO₂ falls from 2,000 to 1,750 tonnes. Try this prompt with an agent that can read the checkout.

> Follow skills/carbon-lmdi/SKILL.md on the example. Check the residual and explain which two effects offset growth. Identify which claims would need causal evidence.

| Contribution (tCO₂) | Output | Energy intensity | CO₂ per unit of energy | Total |
|---|---:|---:|---:|---:|
| 2020 → 2025 | +417.77 | −326.43 | −341.35 | −250.00 |

Components are rounded independently. Totals use unrounded quantities. This accounting identity does not establish causation. A combustion inventory alone cannot establish net zero.

## Choose a skill

| Skill | Use | Example |
|---|---|---|
| [pdf-sentence-extractor](skills/pdf-sentence-extractor/SKILL.md) | Locate cross-page quotations and blank pages | [Input](skills/pdf-sentence-extractor/example.json) → [Output](skills/pdf-sentence-extractor/expected.json) |
| [citation-audit](skills/citation-audit/SKILL.md) | Resolve citation keys and flag ambiguous matches | [Input](skills/citation-audit/example.json) → [Output](skills/citation-audit/expected.json) |
| [evidence-matrix](skills/evidence-matrix/SKILL.md) | Check verbatim excerpts against supplied passages | [Input](skills/evidence-matrix/example.json) → [Output](skills/evidence-matrix/expected.json) |
| [research-gap](skills/research-gap/SKILL.md) | Map coverage across a screened sample | [Input](skills/research-gap/example.json) → [Output](skills/research-gap/expected.json) |
| [energy-carbon-inventory](skills/energy-carbon-inventory/SKILL.md) | Calculate combustion CO₂ by fuel in tonnes | [Input](skills/energy-carbon-inventory/example.json) → [Output](skills/energy-carbon-inventory/expected.json) |
| [life-cycle-assessment](skills/life-cycle-assessment/SKILL.md) | Product carbon footprint, lifecycle impacts and sensitivity | [Input](skills/life-cycle-assessment/example.json) → [Output](skills/life-cycle-assessment/expected.json) |
| [carbon-lmdi](skills/carbon-lmdi/SKILL.md) | Decompose emissions into three drivers | [Input](skills/carbon-lmdi/example.json) → [Output](skills/carbon-lmdi/expected.json) |
| [regression-audit](skills/regression-audit/SKILL.md) | Check estimates, uncertainty, significance and N by model | [Input](skills/regression-audit/example.json) → [Output](skills/regression-audit/expected.json) |
| [coefficient-plot](skills/coefficient-plot/SKILL.md) | Render an editable interval plot as SVG | [Input](skills/coefficient-plot/example.json) → [Output](skills/coefficient-plot/expected.json) |
| [replication-preflight](skills/replication-preflight/SKILL.md) | Scan a Stata project inventory for replication gaps | [Input](skills/replication-preflight/example.json) → [Output](skills/replication-preflight/expected.json) |
| [reviewer-response](skills/reviewer-response/SKILL.md) | Match reviewer requests to edits and quotes | [Input](skills/reviewer-response/example.json) → [Output](skills/reviewer-response/expected.json) |

## Case study · Check a carbon price regression

> Use the regression-audit fixture to identify cells in M1 that need review. Then plot the two models from the separate coefficient-plot example.

In demo-07, p = 0.078 calls for one star under the example convention. The table prints three and reports N = 180 instead of 178. The figure uses separate synthetic estimates.

![Two carbon price estimates with confidence intervals](figure.svg)

## Using the skills

Copy a complete skill folder into your client’s skills directory or point the agent at a SKILL.md directly. With [Agent Skills Manager](https://github.com/AGIShare/Agent-Skills-Manager) checked out alongside this repository, preview the operation below. Append --apply only after reviewing paths.

```sh
node ../Agent-Skills-Manager/cli.mjs sync --from skills --to @codex
```

Direct PDF input optionally uses PyMuPDF. Scans require separate OCR and review. The text field joins raw spans, while display_text suggests spaces across English page breaks. Citation matching does not verify publication authenticity. Regression checks need structured JSON transcribed from the run, e.g. from [Stata Workbench](https://github.com/AGIShare/dsh-stata-workbench). All cases are synthetic. Remove confidential information before sharing.

Methods · [JRC, LMDI](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC115210/kjna29665enn.pdf#page=10) · [AEA, Stata dependencies](https://aeadataeditor.github.io/aea-de-guidance/preparing-replication-package-step3)
