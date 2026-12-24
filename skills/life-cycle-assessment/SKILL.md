---
name: life-cycle-assessment
description: "Screen product life cycle impacts and carbon footprints from activity data and factors. Use for LCA, PCF, embodied carbon, energy supply chains, stage hotspots and yield scenarios. 产品全生命周期评价、碳足迹与情景分析。"
---

# Product life cycle assessment · 产品生命周期评价

Use this skill for product systems and services, including electricity, batteries, hydrogen and manufactured goods. It combines an activity inventory with **pre-characterised impact factors**. The climate result is a screening product carbon footprint. Add other indicators when studying trade-offs.

## Run the example · 运行案例

From this folder with Python 3.10+ and the standard library, run

```sh
python scripts/run.py example.json
python test_skill.py
```

Copy [example.json](example.json) to a study file. Keep it alongside the results so activity sources, allocation fractions and factor versions remain traceable. The [reference result](expected.json) uses **fictitious data only**. Replace all factors before real use.

> For this rooftop PV system, calculate emissions per delivered kWh. Which stage dominates? Compare cleaner manufacturing power and lower lifetime output. Report acidification separately.

## Study protocol

1. **Goal and scope.** Define the service, location, period, technology, lifetime and audience. Set functional_unit to one quantified service and functional_units to the number delivered by the inventory. For 1,000 kWh per unit and 30,000 kWh lifetime delivery, enter 30. Use net output after losses. Only compare systems delivering the same service under equivalent boundaries.
2. **Inventory.** Use physical measurements, bills of materials, transport distances × tonnes and lifetime maintenance. Record each activity once. Check overlaps between upstream factors and separately entered processes. Determine whether a supplier dataset already includes transport or allocation. Require an explicit allocation rule, cutoffs, and reasons for missing stages. Collect source, vintage, geography and system boundary for every factor. Keep missing data unresolved rather than entering zero.
3. **Impact assessment.** Use one compatible method/version per indicator across all activities. For climate, supply kg CO2e per activity unit with a documented time horizon. Never apply a second GWP conversion to a CO2e factor. For each indicator, sum amount × allocation × factor and divide by functional_units. Keep unlike categories separate. Only claim coverage of the impacts modelled.
4. **Interpretation.** Report the boundary, unit, stage totals, leading activities, assumptions, data gaps and uncertainty. Confirm that activities and stages sum to the same result. Vary major drivers independently. Distinguish a change in the yield denominator from an actual reduction in inventory emissions. Check sensitivity to life, grid mix and data quality before interpreting a ranking.

## Input rules · 输入规则

| Field | Rule · 规则 |
|---|---|
| boundary | `cradle-to-gate` includes materials and manufacturing through factory exit. `cradle-to-grave` also includes distribution, use, end_of_life. 工厂大门边界将上游运输计入原料或制造。 |
| excluded_stages | Optional object mapping an in-scope stage to a reason. Example `{"use":"Passive component with no operational inputs"}`. Any such exclusion flags partial coverage. 排除整阶段时注明依据。 |
| indicators | Require climate in kg CO2e. Each extra key has its own unit and method. 例如酸化影响可按所选方法提供 kg SO2e。 |
| inventory | Unique id, stage, amount, unit, activity_source, allocation, factor_per, factors and factor_source per row. 每行活动量与因子分母的单位必须完全一致。 |
| allocation | Fraction above zero and at most 1. Use 1 for already allocated inputs. 避免重复分配，多个联产品的分配比例在清单外核对。 |
| scenarios | Each independent case can replace functional_units or individual activity amounts and factors by id. Overrides are absolute. Unspecified values retain the baseline. 情景独立对照基准，替换值填绝对数。 |

## 中文研究流程

> 用光伏示例核算每交付 1 千瓦时电的碳足迹，定位排放贡献最大的环节。比较制造用电因子降低和寿命期净发电量减少，单列酸化影响。

1. 先写清产品、研究目的、功能单位、地区、年份和寿命。以净交付服务量为分母。工厂大门口径应使用出厂产品的功能或声明单位，不能把部分结果当成完整使用期足迹。
2. 逐项清点原材料、生产、配送、使用维护和报废处理。把仓储、包装、运输等归入相应阶段。逐项记录活动数据和因子的出处、版本及适用范围。缺失值保留为待补项，避免把供应商因子已包含的环节重复相加。
3. 为每类影响使用一致的表征方法。各项活动量乘分配比例和单位影响因子，按阶段合计后除以功能单位数量。已折算为 CO2e 的因子无需再次乘全球变暖潜势。比较碳足迹时检查时间尺度，按需要将 kg 转为 g。
4. 报告各阶段占比、热点活动和情景变动，核对分项与总量。分析数据质量、遗漏、寿命和电力结构等假设。基准为零时百分比返回 null。全阶段均有记录仅表示阶段覆盖，不能证明清单完整。

## Limits · 使用边界

The calculator takes nonnegative burdens and externally prepared factors. It does not solve a background process network, model carbon storage, credit recycling or offsets, or certify a study. Escalate cases involving removals, time-dependent releases or substitution to a dedicated model. Review applicable product category rules before external comparisons.

仅用于初筛。脚本不含商业数据库，不计算背景过程网络、负排放、替代收益或跨期碳储存。避免把光伏替代电网的减排量直接从产品碳足迹中扣除。对外比较须核对适用的产品种类规则，不能凭本结果宣称碳中和或通过认证。

[GHG Protocol Product Standard](https://ghgprotocol.org/product-standard) · [JRC impact categories and characterisation](https://eplca.jrc.ec.europa.eu/uploads/LCIA-characterization-factors-of-the-ILCD.pdf)
