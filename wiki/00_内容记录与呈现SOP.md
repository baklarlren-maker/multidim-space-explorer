---
title: 内容记录与呈现 SOP（多维空间探索板块治理宪法）
date: 2026-12-23
category: 治理规范
stars: 5
priority: ⭐⭐⭐⭐⭐ 必读基石
status: final
summary: 固化本工作组“记录什么、怎么记录、呈现什么、怎么呈现”及 Raw/Wiki/Daily 三层分流、必读星级准入、三端同源降级与自动化 Lint 门禁铁律。
source_raw:
  - raw/README.md
  - raw/github-api/fetch_meta.json
tags:
  - sop
  - governance
  - ssot
  - must-read
---

> **Obsidian 关联导航**：[[03_多维空间必读路线图]] · [[01_多维空间维度认知手册_从0D到无穷维]] · [[02_精华总结报告_黄金工具链与MVP路线]] · [返回总驾驶舱](../README.md)

# 内容记录与呈现 SOP（三端治理样板间宪法）

> **核心目标**：以本仓库（GitHub / Obsidian 同源）为唯一真相源（SSOT），融合 `ruanyf/weekly`（期刊节奏）、`HelloGitHub`（极简卡片）、`awesome-deep-learning-papers`（准入门槛与核验）、`Deep-Learning-Papers-Reading-Roadmap`（必读星级路线图）与 `BEPb/BEPb`（视觉骨架与三端降级），做到**一眼知全貌、必读有星级、日常高可读、源头可追溯、三端不走样**。

---

## 一、三层内容分流铁律（Raw vs Wiki vs Daily）

| 层级 | 目录 | 定位与职责 | 记录什么（准入内容） | 怎么记录（强制规范） | 怎么呈现（阅读面向） |
|---|---|---|---|---|---|
| **L1 原生态证据层** | `raw/` | 全量证据底座（只增不改） | GitHub API 原始响应 JSON、ESA Gaia 原始星表 CSV、卫星元数据、物理实验引用档案、长逐字稿/原件 | 按 `raw/<来源类别>/` 分区，保留抓取时间戳与原始 URL；**禁止在原件里改写事实** | 不在首页平铺；仅供 `wiki/` 与 `daily/` 通过 `source_raw` 溯源和脚本复算 |
| **L2 归纳提炼必读层** | `wiki/` | 高密度认知资产（常青文档） | 维度认知手册、黄金工具链总结、阅读路线图、深度对比综述、治理 SOP | 必须带标准 **YAML Frontmatter**（含 `title`/`date`/`category`/`stars`/`status`/`summary`/`source_raw`/`tags`）；遵循「结论先行→表格/卡片→深解→溯源」骨架 | 面向人类精读；Obsidian 用 `[[双链]]` 织网，GitHub 用锚点与相对链接跳转 |
| **L3 期刊周期更新层** | `daily/` | 持续演进的探索简报 | 每日/每期新挖黑马开源库、物理/空间前沿动态、单次 MVP 实验复盘 | 文件名强制 `daily/YYYY-MM-DD.md`；必带 YAML 头 + 固定 5 大栏目（🔥核心动态 / 💡深度提炼 / 🛠️项目卡片 / 📌关键数据 / 🔗原始信源） | 由 `scripts/update_indexes.py` 自动提取最近 10 期倒序回写至 `README.md` 与飞书表格 |
| **L0 门面驾驶舱** | `README.md` | 全局入口（不堆长文） | 视觉头图、定位句、必读星级表、最新更新倒序索引、交互成品卡片、架构图、工具矩阵 | 严格遵循《展示形式规范》：暗/亮双模本地 SVG、徽章零虚构且必伴文字、Mermaid+ASCII 双图 | GitHub & Obsidian 直读主源；自动编译出 `feishu/总览_飞书降级版.md` |

---

## 二、必读星级与硬核准入配额标准

坚决反对“垃圾链接堆砌”（学 `terryum/awesome-deep-learning-papers` 与 `floodsung/Reading-Roadmap`）：

| 星级标签 | 定义 | 准入门槛（须同时满足） | 适用范围 |
|---|---|---|---|
| **⭐⭐⭐⭐⭐ 必读基石** | 不可替代的核心认知或行业底座 | ① 解决根本认知卡点或属行业事实标准；② 100% 原始数据核验通过；③ 配套可运行示例或交互演示 | 每板块严格控制在 **3~5 篇核心文档** / 每方向 Top 2~3 神库 |
| **⭐⭐⭐⭐ 强推精读** | 高信号高提效的垂直利器或前沿突破 | ① 近 180 天内活跃（或明确标为经典基石）；② 相比同类具备不可替代优势；③ 已实测或在真实场景验证 | 核心主表精选库、重点专题复盘、高质量 MVP |
| **⭐⭐⭐ 选读参考** | 扩展视野的交叉学科/细分实验 | ① 来源真实可靠；② 具备独特视角但硬件/学习门槛较高或偏小众 | 边缘细分工具、待评审黑马池（Excel Sheet 06） |

---

## 三、单条推荐“30 秒扫读卡片”写法规范（学 `HelloGitHub`）

任何写进 `daily/` 或 `README.md` 的开源库/论文/工具推荐，统一采用如下精简结构（禁止甩裸链接或贴几千字原文）：

```markdown
#### 🛠️ `owner/repo` — 一句话核心定位（⭐⭐⭐⭐⭐ | 实测 Stars / 语言）
- **核心亮点**：30 字以内讲清它凭什么不可替代
- **适用场景**：具体解决什么探索或提效问题
- **本机适配**：CPU/核显直跑 / 需云 GPU / 浏览器直开
- **直达入口**：[GitHub 仓库](https://github.com/owner/repo) · 溯源：`raw/github-api/cache/repos/owner__repo.json`
```

---

## 四、三端（GitHub / Obsidian / 飞书）同源降级对照

| 呈现元素 | GitHub (`README.md`) | Obsidian Vault（直接打开本目录） | 飞书 (`feishu/总览_飞书降级版.md` + 多维表格) |
|---|---|---|---|
| **顶/底分隔条** | `<picture>` 自适应暗/亮双模本地 SVG | 原生可读（暗/亮均清晰） | 降级为标准水平分割线 `---` |
| **横幅头图** | `assets/banner-header.png` | 原生显示本地 PNG | 保留内嵌 PNG 占位/上传插图 |
| **状态与技术徽章** | `shields.io` 增强 + 必带文字标签 | 离线不显示外链图时文字表 100% 完整 | **零 `shields.io` 外链图**，全转纯文字结构化表格 |
| **系统架构图** | Mermaid 渲染 + ASCII 底座 | Mermaid 渲染 + `[[双链]]` 图谱 | **零 Mermaid 代码块**，仅保留 ASCII 文本图 |
| **最新更新索引** | 自动回写倒序 Markdown 表 | 同源直读 | 自动同步导出为 8 列多维表格 CSV，便于手机端按星级筛选 |

---

## 五、自动化门禁执行纪律（防人为/Agent 走样）

每次新增日报、沉淀文档或刷新宝典后，必须运行（已集成进根目录 `一键刷新.bat`）：

```powershell
cd scripts
uv run --python 3.12 --with pyyaml python update_indexes.py
uv run --python 3.12 --with pyyaml python lint_vault.py
```

`lint_vault.py` 会自动拦截以下 6 类违规：
1. `wiki/` 或 `daily/` 缺失 YAML Frontmatter 或必填键（`title`/`date`/`category`/`stars`/`status`/`summary`/`source_raw`/`tags`）。
2. `source_raw` 指向的本地 `raw/` 文件不存在（断链溯源）。
3. 超过 3000 字的长文缺失核心摘要或结构化表格（防止原始长文本直接污染提炼层）。
4. `README.md` 徽章虚构仓内不存在的编程语言。
5. `README.md` 工具矩阵表缺少伴随文字标签（防“只看图不识字”）。
6. `feishu/总览_飞书降级版.md` 误残留 `shields.io` 外链图或 `mermaid` 代码块，或章节结构与主源分叉。
