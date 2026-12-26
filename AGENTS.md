# AGENTS.md · 《多维空间维度探索》专项工程规则（本仓库内始终生效）

> 本文件为 Antigravity 专项工作区常驻规则。无论在手提电脑还是台式机，只要在 Antigravity 中打开本文件夹（`多维空间维度探索`，对应 GitHub 公开仓 `baklarlren-maker/multidim-space-explorer`），即自动继承本项目的全部工程红线、渲染标准与三端同步纪律。

## 1. 单一真相源与严格项目隔离
1. **唯一主库（SSOT）**：本目录（`多维空间维度探索/`）是唯一真相源。Obsidian、GitHub 公开仓、飞书私有知识库与多维表格全部由本仓脚本单向同步生成，**禁止在发布端手工篡改正文导致分叉**。
2. **多项目严格隔离**：一切读写与产物仅限本目录内，**严禁将其他工作区/历史项目的文件、术语或路径混入本目录**，也严禁把本项目的产出写到其他无关目录。

## 2. 数据真实性与零编造铁律（最高优先级）
1. **GitHub 数据零编造**：严禁凭记忆估算任何仓库的 Stars、Forks、Watchers、最近提交日期或链接；所有指标必须通过 `scripts/fetch_github.py` 经 GitHub REST API 实测抓取并落盘 `raw/github-api/cache/repos/`。
2. **Watchers 字段防坑**：真实订阅/查看数必须取单仓库接口的 `subscribers_count`，绝不误用历史别名 `watchers_count`。
3. **科学与天文数据真实性**：物理额外维实验约束（Eöt-Wash 2020、GW170817 2018、LHC Run 2 PDG）、ESA Gaia DR3 3,500 颗恒星坐标、Copernicus 30m DEM 与 Sentinel-2A 影像、12 张 NASA 星球贴图均来自真实公开源并归档于 `raw/`。查不到就明说，绝不捏造。

## 3. Windows 本机环境与命令规范
1. **Python 执行一律走 `uv`**：系统默认 `python.exe` 常为空壳，一律使用 `uv run --python 3.12 --with <依赖> python ...`，严禁裸调 `python`。安装大型依赖轮子（如 `rasterio`、`imageio-ffmpeg`）时先设镜像 `$env:UV_DEFAULT_INDEX="https://pypi.tuna.tsinghua.edu.cn/simple"`。
2. **PowerShell 5.1 语法**：禁用 `&&` / `||`，改用 `;` 并检查 `$LASTEXITCODE`；调用飞书 CLI 一律用 `lark-cli.cmd`（避免 `.ps1` 执行策略拦截）；Python 调 `gh` 时用 `shutil.which("gh")`。
3. **双机双轨硬件适配**：交付端交互 HTML 严守纯浏览器原生 Canvas + WebGL1 / 零外部依赖标准，确保在笔记本 2G 核显也能 60fps 流畅运行；在台式机（`D:\Antigravity工作文档\多维空间维度探索`，Ultra 7 265K + 47.4GB RAM + RTX 5070 Ti 16GB CUDA 12.8）执行离线科学数据烘焙、广义相对论高采样光追或高清视频渲染时，允许按需启用多核并行与本地 GPU/CUDA 加速。

## 4. 交互可视化与动效交付标准
1. **零 CDN 离线单文件**：所有演示 HTML 必须断网双击即开，不依赖可能失效的外部 CDN。
2. **开机即播动态科普体验**：拒绝静态干瘪图表！交互实验室与 MVP 网页默认开启 60fps 自动编排演播（带纪录片同步字幕、进度条、可选浏览器离线中文语音旁白），手动拖滑块时平滑切入精调，滑块读数必须与自动演播实时同步。
3. **真实星球与物理精度**：地球、月球、太阳及八大行星必须采用真实 NASA 等距柱状贴图（严格 Power-of-Two 尺寸兼容 WebGL1 `REPEAT`）+ 原生 WebGL 3D 球面着色器（含昼夜晨昏线、大气散射、云层、夜灯），**严禁用简陋色块椭圆充当星球**；宇宙尺度换算须严格按真实物理锚点校准。
4. **交付前必须浏览器实测**：任何 HTML 修改后须起本地预览服务经浏览器实操验证 **0 Console / WebGL 报错**、无画布高度膨胀与顶栏折行、并肉眼审查截图后方可交付。

## 5. 内容治理、门禁校验与三端同步
1. **三层内容分流**：原始数据只增不改存 `raw/` → 提炼文档带完整 YAML Frontmatter 与 `source_raw` 溯源存 `wiki/` → 周期探索进展按期存 `daily/YYYY-MM-DD.md`。
2. **改完必跑门禁**：
   - 修改宝库数据后必跑：`scripts/build_excel.py` + `scripts/verify_excel.py`（零空值、零公式错误、随机现网抽查 PASS）。
   - 修改文档或首页后必跑：`scripts/update_indexes.py` + `scripts/lint_vault.py`（6/6 门禁全过）。
3. **隐私隔离红线**：`raw/feishu-sync-state.json`、`*.mp4`、`*.npz` 与个人凭据由 `.gitignore` 严格拦截，**永不推送到公开 GitHub 仓库**。
4. **三端同步顺序**：本地门禁 PASS → 确认推送 GitHub `origin main`（Windows 下若遇 TLS 报错已配 `http.sslBackend openssl`）→ `scripts/sync_feishu.py --push` 幂等同步飞书知识库与多维表格。

## 6. 专项技能入口
- 完整工具链清单、脚本命令、渲染架构、排坑手册与换机复刻流程见专项技能：[`.agents/skills/multidim-space-explorer/SKILL.md`](.agents/skills/multidim-space-explorer/SKILL.md)
- 新电脑迁移与落地操作指南见：[`MIGRATION_换机迁移与落地指南.md`](MIGRATION_换机迁移与落地指南.md)
