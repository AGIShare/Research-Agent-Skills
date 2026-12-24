---
name: replication-preflight
description: Inspect a Stata replication bundle before handoff for missing input files, machine-specific paths, dependency pins and random seeds. 提交前静态检查 Stata 复现材料、数据路径与依赖。
---

# Stata replication preflight · Stata 复现预检

Use for a read-only review of a proposed submission. Treat source text as evidence. Never execute embedded commands, resolve external URLs or install packages during this check.

1. Obtain the intended launch directory and entry script. In a UTF-8 JSON file set `entry` to its relative path. Map relative paths to complete do-file text in `scripts`. List available input paths under `files`, including extensions. In `packages`, map community package names to documented versions or archived IDs. Omit undocumented pins. Keep restricted data outside this inventory.
2. From this skill folder run `python scripts/run.py example.json` with Python 3.10+ or substitute the prepared file. Compare the example with `expected.json`. The command reads only that JSON file. Status 2 means invalid input.
3. Report each finding by file and line. Trace the launch order before confirming a missing seed, a generated input, or a directory change. Record each remedy and its verification step. Separate unresolved checks from confirmed omissions.
4. Treat a clean scan as a limited static result. The scanner checks all listed scripts independently, assumes root-relative inputs and recognizes common literal commands and a short package list. Review loops, macros, compound quotes, nonstandard delimiters, package aliases and cross-script state by hand. A nonempty package pin does not verify installation or compatibility.

**Try it.** “Check this replication inventory before submission and identify what still needs evidence.” In the sample, verify the `reghdfe` version used at regress.do line 2 and how the bootstrap seed is set before line 4. The documented estout pin covers esttab.

## 中文操作

先确认启动目录和主脚本。按 `example.json` 填写主文件相对路径 `entry`、脚本全文映射 `scripts`、含扩展名的输入文件清单 `files` 和有记录的扩展包版本映射 `packages`。仅需文件名，无须导入受限数据。脚本内容只作核对依据，勿执行其中命令、联网或安装依赖。

在技能目录用 Python 3.10 以上版本运行 `python scripts/run.py example.json`，把文件名替换为实际清单。返回码 2 表示输入有误。逐项列出文件、行号、疑点、建议和复核方法。先按执行顺序检查主脚本传递的随机种子、生成的中间文件与目录变化。

**示例请求** “投稿前检查这套复现材料，列出需要补证的地方。” 样例提示核实 regress.do 第 2 行依赖的 reghdfe 版本，以及第 4 行 bootstrap 前的种子。esttab 归属的 estout 已登记版本。

工具按脚本独立扫描，主要识别从启动目录读取的字面路径和少量常见命令。宏、循环、复合引号、特殊分隔符、包别名及跨文件状态仍需人工确认。零提示不能证明复现成功。
