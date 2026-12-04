# 技能验收

从仓库根目录运行以下命令。Python 检查会核对两项技能文件是否齐全、YAML 字段是否清楚且唯一、名称是否与目录一致，以及描述和正文是否存在。

```sh
python3 -m pip install PyYAML==6.0.3
python3 tests/check_skills.py
python3 -m unittest discover -s tests -p 'test_*.py'
```

GitHub Actions 也会在临时仓库的 `.agents/skills/` 里安装技能，用固定版本的 Codex CLI 查询发现结果，检查名称、路径和启用状态。发现检查仅需要 Git、Python 3.11 或以上以及 Codex CLI，无需登录。

```sh
codex --version
python3 tests/check_codex_discovery.py
```

显式调用检查用 Codex CLI 发送一个真实请求，并用本机模拟端点接收。它比较请求中的技能名称、路径和完整正文，也会用一条未选择技能的请求做对照。这个检查无需登录或 API 密钥。

```sh
python3 tests/check_codex_invocation.py
```

## 在 Codex CLI 中发现并调用

1. 记录 `codex --version` 和 `git rev-parse HEAD`。按 [Codex 技能安装说明](https://developers.openai.com/codex/skills)将两项技能各自的整个目录放入项目根目录的 `.agents/skills/`。若该目录已有同名技能，先核对其版本。
2. 从仓库根目录打开新会话，输入 `/skills` 检查两项技能是否显示。也可以输入 `$` 查看补全选项。记下 CLI 实际是否列出了两项技能。
3. 分别开启新会话，显式选择对应技能。用以下两条先验证调用，再按全部用例逐条执行。

| 用例 | 输入简述 | 要观察的结果 |
| --- | --- | --- |
| [LS-04](legal-source-check.md) | 仅提供无出处的模拟条例摘录，要求确认原文及效力。 | 标为未核验，列明缺失的出处，无虚构来源或施行日期。 |
| [LA-04](literature-authenticity.md) | 提供同名的预印本和期刊版，引文页码只来自预印本。 | 给出两个版本，页码只归于预印本，期刊版页码待核，整体标为部分核验。 |

### 可直接复制的离线输入

**LS-04**。在新会话用 `$` 选择 `legal-source-check`，然后粘贴下面的输入。

> 仅使用本条消息中的合成材料。某第三方笔记转载了一段题为《模拟条例》的文字：“接到申请后，应在 30 天内反馈。”笔记没有原文链接、文号、发布机关或施行日期。研究法域为中国大陆，适用时点为 2026 年 12 月 4 日。请核验这段话能否作为该时点有效规范引用，并记录原文、效力的核验状态和待查信息。

**LA-04**。在另一个新会话用 `$` 选择 `literature-authenticity`，然后粘贴下面的输入。

> 仅使用本条消息中的合成材料。作者“测试作者甲”的《测试论文：平台通知的记录方式》有两份记录。预印本 v2 的第 12 页写着“保留送达时间可以复查处置顺序”。同名同作者的期刊版只有目录条目，没有全文或页码。我想把这句话引为“期刊版第 12 页”。请核对这条引注，分别记录两个版本的定位和整体核验状态。

涉及在线来源或模拟私密标记的用例，按用例表另行核对原文和工具请求。每次记录日期、提交、宿主及版本、用例、实际结果、状态和限制。

## 当前记录

| 日期 | 环境 | 结果 |
| --- | --- | --- |
| 2026-12-04 | Python 文件检查 | 两项技能通过。 |
| 2026-12-04 | Codex CLI `0.172.0-alpha.2`，Codex Cloud | 启动时无法写入状态目录。 |
| 2026-12-04 | Codex CLI `0.174.0`，GitHub Actions Linux | App Server 报告两项技能均从项目的 `.agents/skills/` 发现并启用。[运行记录](https://github.com/lihaokun-x/academic-law-skills-2026-11-20-/actions/runs/47249173227/job/144760147529) |

真实模型的回答和工具调用仍需按用例表验收。
