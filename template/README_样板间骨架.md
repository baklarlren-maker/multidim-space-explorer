<!-- 样板间标准 README.md 骨架（双仓型兼容：公开仓按需取消注释，私有仓严格保持注释关闭！） -->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/divider-top-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/divider-top-light.svg">
  <img alt="top-divider" src="assets/divider-top-light.svg" width="100%">
</picture>

<h1 align="center">🌌 <工作组/专题库名称></h1>
<p align="center"><strong><一句话中文定位> · <One-line English Positioning></strong></p>

<p align="center">
  <img src="assets/banner-header.png" alt="Header Banner" width="100%" />
</p>

<!-- 徽章铁律：仅标仓内真实存在的后缀与工具！私有仓严禁启用下方公开统计注释区 -->
<p align="center">
  <img src="https://img.shields.io/badge/Status-Active-2EA043?style=flat-square" alt="Status: Active" />
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/Knowledge-Markdown%20%2F%20Obsidian-7C3AED?style=flat-square&logo=obsidian&logoColor=white" alt="Markdown / Obsidian" />
  <img src="https://img.shields.io/badge/Vault%20Lint-Passing-10B981?style=flat-square" alt="Vault Lint Passing" />
  <!-- [公开仓上线后启用]
  <img src="https://img.shields.io/github/stars/OWNER/REPO?style=flat-square&logo=github" alt="GitHub Stars" />
  <img src="https://img.shields.io/github/forks/OWNER/REPO?style=flat-square&logo=github" alt="GitHub Forks" />
  -->
</p>

> **定位声明**：<一句话定稿定位，三端口径完全一致，绝不在展示层改写事实。>

---

## ⭐ 必读快速入口（Reading Roadmap）

| 必读星级 | 文档 / 入口 | 解决什么核心问题 | 类型 |
|---|---|---|---|
| ⭐⭐⭐⭐⭐ | [必读文档 1](wiki/...) | <30 秒看懂价值> | 核心基石 |
| ⭐⭐⭐⭐⭐ | [必读文档 2](wiki/...) | <30 秒看懂价值> | 路线图 |
| ⭐⭐⭐⭐⭐ | [内容记录与呈现 SOP](wiki/00_内容记录与呈现SOP.md) | 明确记什么、怎么记、Raw 与 Wiki 分流 | 治理规范 |

---

## 📰 最新更新索引（Auto-Generated · 倒序 Top 10）

<!-- DAILY_INDEX_START -->
（运行 `scripts/update_indexes.py` 自动从 `daily/` 回写，禁止手工维护）
<!-- DAILY_INDEX_END -->

---

## 🏗️ 三层分流与三端同源架构

```mermaid
flowchart LR
  RAW["raw/ 原生态只读归档"] --> WIKI["wiki/ & daily/ 提炼层"]
  WIKI --> GATE["scripts/lint_vault.py + update_indexes.py"]
  GATE --> GH["GitHub README.md"]
  GATE --> OB["Obsidian Vault"]
  GATE --> FS["feishu/ 降级文档 + 多维表格"]
```

```text
[raw/ 原生态只读归档] ──(source_raw 溯源)──▶ [wiki/ 常青必读 & daily/ 期刊简报]
                                                       │
                             ┌─────────────────────────┴─────────────────────────┐
                             ▼                                                   ▼
             [scripts/update_indexes.py]                             [scripts/lint_vault.py]
              自动回写 README + 编译飞书                              6 项规范门禁自动拦截
                             │
         ┌───────────────────┼───────────────────┐
         ▼                   ▼                   ▼
   GitHub README       Obsidian Vault      飞书降级文档+多维表
  (全视觉增强层)       ([[双链]]原生读)     (零外链图+纯ASCII)
```

---

## 🛠️ 工具栈与三端落点矩阵（离线去图仍 100% 可读）

| 分层 | 视觉增强徽章 | 真实技术 / 载体文字说明 | 仓内落点 |
|---|---|---|---|
| 语言与载体 | ![Markdown](https://img.shields.io/badge/-Markdown-1F2937?style=flat-square&logo=markdown&logoColor=white) ![Python](https://img.shields.io/badge/-Python%203.12-3776AB?style=flat-square&logo=python&logoColor=white) | Markdown（`.md` 正文）、Python 3.12（`uv run` 脚本）、JSON/CSV（原始证据） | `wiki/`、`scripts/`、`raw/` |
| 编译与门禁 | ![YAML](https://img.shields.io/badge/-YAML%20Frontmatter-CB171E?style=flat-square) | `lint_vault.py` 门禁校验 + `update_indexes.py` 索引与飞书降级编译 | `scripts/` |
| 三端呈现 | ![GitHub](https://img.shields.io/badge/-GitHub-181717?style=flat-square&logo=github&logoColor=white) ![Obsidian](https://img.shields.io/badge/-Obsidian-7C3AED?style=flat-square&logo=obsidian&logoColor=white) | GitHub 公开/私有主源、Obsidian 同源 Vault、飞书纯文字降级文档与多维表 | `README.md`、`feishu/` |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/divider-bottom-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/divider-bottom-light.svg">
  <img alt="bottom-divider" src="assets/divider-bottom-light.svg" width="100%">
</picture>

<p align="center"><sub>以本仓库为单一真相源（SSOT）· 三端同源 · 数据 100% 可溯源</sub></p>
