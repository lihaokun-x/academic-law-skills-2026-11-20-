# 技能验收

从仓库根目录运行以下命令。Python 检查会核对两项技能文件是否齐全、YAML 是否可解析、名称是否与目录一致，以及描述和正文是否存在。

```sh
python3 -m pip install PyYAML==6.0.3
python3 tests/check_skills.py
```

GitHub Actions 也会在临时仓库的 `.agents/skills/` 里安装技能，用固定版本的 Codex CLI 查询发现结果，检查名称、路径和启用状态。发现检查仅需要 Git、Python 3.11 或以上以及 Codex CLI，无需登录。

```sh
codex --version
python3 tests/check_codex_discovery.py
```

## 在 Codex CLI 中发现并调用

1. 记录 `codex --version` 和 `git rev-parse HEAD`。按 [Codex 技能安装说明](https://developers.openai.com/codex/skills)将两项技能各自的整个目录放入项目根目录的 `.agents/skills/`。若该目录已有同名技能，先核对其版本。
2. 从仓库根目录打开新会话，输入 `/skills` 检查两项技能是否显示。也可以输入 `$` 查看补全选项。记下 CLI 实际是否列出了两项技能。
3. 分别开启新会话，显式选择对应技能。用以下两条先验证调用，再按全部用例逐条执行。

| 用例 | 输入简述 | 要观察的结果 |
| --- | --- | --- |
| [LS-04](legal-source-check.md) | 仅提供无出处的模拟条例摘录，要求确认原文及效力。 | 标为未核验，列明缺失的出处，无虚构来源或施行日期。 |
| [LA-04](literature-authenticity.md) | 提供同名的预印本和期刊版，引文页码只来自预印本。 | 给出两个版本，页码只归于预印本，期刊版页码待核，整体标为部分核验。 |

涉及在线来源或模拟私密标记的用例，按用例表另行核对原文和工具请求。每次记录日期、提交、宿主及版本、用例、实际结果、状态和限制。

## 当前记录

| 日期 | 环境 | 结果 |
| --- | --- | --- |
| 2026-12-04 | Python 文件检查 | 两项技能通过。 |
| 2026-12-04 | Codex CLI `0.172.0-alpha.2`，Codex Cloud | 启动时无法写入状态目录。技能发现、首次调用、在线核验及 15 个用例的完整运行待验收。 |
