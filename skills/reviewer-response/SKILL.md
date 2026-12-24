---
name: reviewer-response
description: Reconcile reviewer requests with response drafts, revision locations and exact quotations before resubmission. 逐条核对审稿意见、回复、修订定位和原文证据，找出漏答与缺证。
---

# Response ledger · 审稿回复跟踪

1. Split multipart requests into atomic comments with stable IDs such as R1.2a. Preserve original wording. Build a UTF-8 JSON file as in `example.json`. Keep reviewer identities out. In `comments` give each item an `id` and `text`. In `sources` map precise labels to actual excerpts. Prefix revised manuscript locations with `revision:` and include page and line or table coordinates. Label logs and prior drafts separately.
2. In `replies` map each `id` to a `response`, a `decision` (changed, partial, declined or clarified) and an `evidence` array. For each item supply `source` and an exact `quote`. Changed or partial responses require a revised passage. Give a `reason` for partial or declined changes. When evidence is missing, leave the gap visible.
3. Run `python scripts/run.py example.json` from this folder with Python 3.10+ and substitute your input path. Compare the sample with `expected.json`. Invalid data and duplicate IDs return status 2. Check both open items and orphan replies. Matching is case-sensitive and normalizes Unicode NFC and whitespace. Repeated quotes need wider context.
4. Review the meaning of every match against the request, manuscript version and actual result. A matched quote only locates text. Draft a concise thank-you, action or reason, then the verified location. Do not claim an unmade revision or send a response on the author's behalf.

**Try it.** “Which comments still need work before I send the response?” In the sample, R1.1 is ready for human review. R1.2 has a log excerpt but lacks the rationale for declining the change. R2.1 has no reply.

## 中文操作

将复合意见拆成独立问题，保留原文，按审稿人和序号分配稳定编号。参考 `example.json` 在 `comments` 登记编号和意见，无需审稿人身份。将真实摘录放入 `sources`，修订稿用 `revision:` 加页码与行号或表格坐标标注，日志和旧稿另行标记。

在 `replies` 按编号填写回复、处理决定和证据数组。每条证据都要给出来源标签和原文引句。已修改 changed、部分修改 partial 需定位到修订稿。部分修改和拒绝修改 declined 需写明理由。只作解释用 clarified。缺失证据时如实留空。

在技能目录执行 `python scripts/run.py example.json`，用实际输入替换样例文件。重复编号及格式错误返回 2。检查未解决条目和找不到对应意见的回复。文本核对区分大小写，对空白和 Unicode NFC 做规范化。重复引句须扩大上下文。命中后仍应核对稿件版本、证据含义与回应是否充分。起草回复时写清处理方式、理由和位置，勿虚构修改或代为发送。

**示例请求** “回复信提交前还有哪些意见需处理？” 样例中 R1.1 待人工核准，R1.2 有聚类日志但缺少拒绝修改的理由，R2.1 尚未回复。
