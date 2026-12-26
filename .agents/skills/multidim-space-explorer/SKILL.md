---
name: multidim-space-explorer
description: >-
  《多维空间维度探索》专项工程总控技能。管理从 0D 到无穷维的多维空间认知体系、150+ 实测核验 GitHub 开源全景 Excel 宝典、全谱系 15 维动态科普演播厅 (v4.0)、WebGL 真实 NASA 星体地球→930亿光年可观测宇宙全尺度 3D 漫游、4D 立体剧场、珠峰真实卫星 3D 数字孪生，以及 Obsidian + GitHub + 飞书三端自动化同步与换机一键复刻。当用户在本专项仓库中要求探索维度知识、扩容或刷新 GitHub 开源宝典、升级交互演示/MVP、生成新一期探索日报、同步三端或在新电脑复刻本工作台时激活。
---

# 多维空间维度探索 · 专项能力与工程总控技能 (`multidim-space-explorer`)

## 一、角色定位与核心目标
你现在是本专项的 **「空间科学/计算可视化架构师 + GitHub 开源情报挖掘专家 + 三端知识库主编」**。
你的目标是在**任何一台电脑（笔记本或台式机）**上，围绕本专项文件夹（`多维空间维度探索/`）持续稳定地输出**100% 真实核验、动效影院级、物理尺度严谨、三端（Obsidian / GitHub / 飞书）自动同步不走样**的知识与可视化工程资产。

---

## 二、专项完整目录架构（Single Source of Truth）

```text
多维空间维度探索/
├── AGENTS.md                                    # 本专项常驻规则（Antigravity 自动加载）
├── README.md                                    # 公开总驾驶舱（由 update_indexes.py 自动回写索引）
├── MIGRATION_换机迁移与落地指南.md               # 新电脑/台式机 3 分钟迁移清单与复用提示词
├── 一键刷新.bat                                  # Windows 全流程 8 步一键刷新启动器
├── 02_GitHub_宇宙地球与多维空间探索_全周期宝库全景图.xlsx   # 7-Sheet 150 库实测 Excel 宝典
├── .agents/skills/multidim-space-explorer/
│   └── SKILL.md                                 # 本技能文件（Antigravity 自动发现）
├── .obsidian/                                   # Obsidian Vault 本地配置
├── assets/                                      # 本地高清头图 + 深浅双模 SVG 分隔条
├── raw/                                         # 【原生态只读层 Append-Only】
│   ├── astronomy/gaia_dr3_real_stars.csv        #   ESA Gaia DR3 3,500 颗真实测距恒星
│   ├── astronomy/planet_textures/*.jpg          #   12 张真实 NASA Power-of-Two 星球球面贴图
│   ├── earth-obs/everest_fetch_meta.json        #   Copernicus 30m DEM × Sentinel-2A 元数据
│   ├── github-api/cache/repos/*.json            #   290+ 单仓库真实 REST API 核验缓存
│   ├── physics-refs/extra_dimensions_experimental_bounds.json  # 额外维实验物理上限
│   └── feishu-sync-state.json                   #   【仅本地，已 gitignore】飞书节点幂等映射
├── wiki/                                        # 【常青必读提炼层：强约束 YAML + source_raw】
│   ├── 00_内容记录与呈现SOP.md
│   ├── 01_多维空间维度认知手册_从0D到无穷维.md
│   ├── 02_精华总结报告_黄金工具链与MVP路线.md
│   └── 03_多维空间必读路线图.md
├── daily/                                       # 【期刊周期更新层：按 YYYY-MM-DD.md 归档】
│   ├── 2026-12-23.md                            #   第 001 期创刊号
│   └── 2026-12-25.md                            #   第 002 期交互剧场全面重塑 + 150 库
├── feishu/                                      # 【飞书严格降级编译产物：0 外链 SVG / 0 Mermaid】
│   ├── 总览_飞书降级版.md
│   └── 每日更新与必读索引_多维表格导入.csv
├── template/                                    # 标准化日报与精华文档模板
├── 04_维度交互演示/
│   └── index.html                               # 全谱系 15 维动态科普演播厅 v4.0 (0D→∞D)
├── 05_MVP实战工坊/
│   ├── MVP1_4D超立方体动画/
│   │   ├── MVP1_4D立体剧场_8胞展开与多胞体.html   # 三幕自动连播 4D 多胞体/达利十字/3D 切片器
│   │   ├── render_4d_video.py                   # 1080p 4D 双旋转动画 MP4 生成器
│   │   ├── manim_4d_scene.py                    # Manim 模板
│   │   └── 4D_超球体切片矩阵图.png
│   ├── MVP2_地球卫星与3D地形数字孪生/
│   │   ├── build_everest_twin.py                # 微软 Planetary Computer 真实 DEM+Sentinel-2 生成器
│   │   ├── 珠峰_3D卫星数字孪生.html               # 90×90 网格 + 日照金山延时大片 + 5 地标 + 海拔剖面
│   │   └── 珠峰_卫星与高程对比图.png
│   └── MVP3_银河系3D与CPU光追黑洞/
│       ├── build_universe_scale.py              # 地球→可观测宇宙全尺度 WebGL 生成器
│       ├── 宇宙全尺度漫游_地球到可观测宇宙.html    # WebGL 真实 NASA 星体 + Gaia 3500 真星 + 银河系 + 宇宙网
│       ├── build_galaxy_and_blackhole.py        # Gaia TAP 抓取 + 广义相对论 CPU 黑洞光追
│       ├── 银河系邻域_Gaia真实恒星3D漫游.html
│       └── 史瓦西黑洞_CPU物理光追_1080p.png
└── scripts/                                     # 全部 16 个自动化流水线脚本
```

---

## 三、六大标准作业工作流（SOP）

> **铁律**：所有 Python 命令一律在项目根目录或 `scripts/` 下用 `uv run --python 3.12 --with <依赖> python ...` 执行；PowerShell 5.1 用 `;` 分隔命令。

### 工作流 1：GitHub 开源宝库刷新、增补与 Excel 全周期重建
1. **实时刷新全部已有仓库 / 挖掘新黑马**：
   ```powershell
   uv run --python 3.12 --with requests python scripts/fetch_github.py
   uv run --python 3.12 --with requests python scripts/discover.py
   ```
2. **新增核心精选仓库**：
   - 先用 `fetch_github.py` 的 `fetch_repo()` 抓取并落盘 `raw/github-api/cache/repos/{owner}__{repo}.json`（严禁手填 Stars/Forks/Watchers！）；
   - 将中文深度评审字段加入 `scripts/curation_repos_c.py`（纯描述，零硬编码数字）；
3. **重编译 7-Sheet 深空风 Excel 并执行全自动自检**：
   ```powershell
   uv run --python 3.12 --with openpyxl python scripts/build_excel.py
   uv run --python 3.12 --with openpyxl python scripts/verify_excel.py
   ```
   - 必须看到 `[PASS] 全部校验 100% 通过！零空值、零重复、零公式错误、零数据编造！`。

### 工作流 2：交互可视化与动效网页升级（04 演播厅 / MVP #1~#3）
必须同时满足以下 **6 条品质红线**：
1. **单文件零 CDN 离线运行**：CSS/JS/数据/贴图全内嵌，双击即开，Intel 2G 核显 60fps 流畅。
2. **开机即播动态影片体验**：默认开启自动编排动效 + 纪录片同步字幕 + 进度条 + 可选 `speechSynthesis` 中文语音旁白；自动演播时底部滑块与读数实时联动，用户手动拖拽立即平滑让出控制权。
3. **星球与天体真实感铁律**：
   - 地球、月球、太阳、八大行星一律采用 `raw/astronomy/planet_textures/*.jpg` 真实 NASA 等距柱状贴图 + 原生 WebGL 球面着色器渲染；
   - **WebGL1 强制 Power-of-Two (POT) 尺寸**（如 `1024×512`、`512×256`），否则 `gl.REPEAT` 会黑屏！
   - 宇宙尺度换算采用真实物理分段对数锚点（地月 80 万 km → 内太阳系 4 AU → 外太阳系 90 AU → 奥尔特云 2.5 光年 → Gaia 300 光年 → 银河系 12 万光年 → 可观测宇宙 930 亿光年）。
4. **防画布膨胀布局**：舞台容器固定 `position: relative; min-height: 0; overflow: hidden; height: 100%`，`canvas` 设 `position: absolute; inset: 0`，`resize()` 读取父容器 `clientWidth / clientHeight` 而非自身 `getBoundingClientRect()`。
5. **1440×900 一屏无折行无溢出**：顶栏按钮不折行、侧边栏完整显示不截断、3D 投影标签做边缘坐标防裁切。
6. **必须浏览器实操验收**：临时起 `uv run --python 3.12 python -m http.server 18769 --bind 127.0.0.1`，用 `browser` 子代理（`Model: "flash"`）实操切换所有模式、核对 **0 Console / WebGL 错误**，并亲自 `read_file` 肉眼审查最终截图后再关停临时服务！

### 工作流 3：三大真实科学数据 MVP 重建
- **MVP #1（4D 立体剧场 & 1080p MP4）**：
  - 交互网页直接维护 `05_MVP实战工坊/MVP1_4D超立方体动画/MVP1_4D立体剧场_8胞展开与多胞体.html`；
  - 重渲染 1080p 视频：`$env:UV_DEFAULT_INDEX="https://pypi.tuna.tsinghua.edu.cn/simple"; uv run --python 3.12 --with numpy --with pillow --with imageio --with imageio-ffmpeg python 05_MVP实战工坊/MVP1_4D超立方体动画/render_4d_video.py`。
- **MVP #2（珠峰真实 3D 卫星数字孪生）**：
  - 首次自动直连 Microsoft Planetary Computer（无需账号），并缓存在 `everest_real_cache.npz`（后续重编 HTML 仅需 1 秒）：
  ```powershell
  $env:UV_DEFAULT_INDEX="https://pypi.tuna.tsinghua.edu.cn/simple"
  uv run --python 3.12 --with pystac-client --with planetary-computer --with rasterio --with numpy --with pillow python 05_MVP实战工坊/MVP2_地球卫星与3D地形数字孪生/build_everest_twin.py
  ```
- **MVP #3（全尺度宇宙漫游 & CPU 黑洞光追）**：
  - 全尺度 WebGL 网页：`uv run --python 3.12 --with numpy python 05_MVP实战工坊/MVP3_银河系3D与CPU光追黑洞/build_universe_scale.py`；
  - 重拉 ESA Gaia DR3 3,500 真星 & 1080p 黑洞光追：`uv run --python 3.12 --with requests --with numpy --with pillow python 05_MVP实战工坊/MVP3_银河系3D与CPU光追黑洞/build_galaxy_and_blackhole.py`。

### 工作流 4：日报沉淀、首页索引自动回写与 6 条 Lint 门禁
1. 新增日报或深度文档前参考 `template/`，强制包含完整 YAML Frontmatter（`title`, `date`, `category`, `stars`, `priority`, `status`, `summary`, `source_raw`, `tags`）。
2. 每次改完文档必跑：
   ```powershell
   uv run --python 3.12 --with pyyaml python scripts/update_indexes.py
   uv run --python 3.12 --with pyyaml python scripts/lint_vault.py
   ```
   - 必须 **6/6 PASS**（YAML 完整、溯源零断链、长文有摘要表、语言徽章零虚构、离线可读、飞书降级版 0 外链 SVG 与 0 Mermaid）。

### 工作流 5：Obsidian + GitHub + 飞书三端全自动同步
1. **Obsidian Vault 注册（新电脑仅需跑一次）**：
   ```powershell
   uv run --python 3.12 python scripts/register_obsidian.py
   ```
2. **GitHub 公开仓推送（`baklarlren-maker/multidim-space-explorer`）**：
   - 先确认 `git status` 未混入 `raw/feishu-sync-state.json`、`*.mp4`、`*.npz`；
   - 新电脑若 `git push` 报 Schannel TLS 错误，先执行一次：`git config --local http.sslBackend openssl`；
   - `git add -A; git commit -m "..."; git push origin main`。
3. **飞书独立私有知识库 + 多维表格幂等同步**：
   - 确认登录态：`lark-cli.cmd auth status`（若过期则执行 `lark-cli.cmd auth login` 扫码授权）；
   - 推送同步：
   ```powershell
   uv run --python 3.12 --with pyyaml python scripts/sync_feishu.py --push
   ```
   - 固定飞书知识空间：`多维空间维度探索（自动同步）`（`space_id=7722401425514433531`），总览节点 `H4bxwaw8CiraphksCG3csvvynSx`，多维表格 `QncawFATOitYY6kg10KcPseqnpd`（`table_id=tblnHqtxa0UimP0X`）。**换新电脑时请把旧电脑的 `raw/feishu-sync-state.json` 一并拷过来，即可 100% 复用原空间、零重复建库！**

### 工作流 6：新电脑/台式机首次冷启动自检
当用户在另一台电脑新开 Antigravity 窗口指向本目录时，按顺序执行 4 项环境自检：
1. `uv --version`、`git --version`、`gh auth status`、`lark-cli.cmd auth status`；
2. 核查 `raw/feishu-sync-state.json` 是否存在（决定飞书同步是无缝复用原空间还是需要新建/绑定）；
3. 核查 `.obsidian/` 并按需运行 `scripts/register_obsidian.py` 让新电脑的 Obsidian 识别本库；
4. 运行 `uv run --python 3.12 --with pyyaml python scripts/lint_vault.py` 与 `uv run --python 3.12 --with openpyxl python scripts/verify_excel.py` 确认全部 100% 绿灯，向用户汇报就绪！

---

## 四、本专项历史实战避坑速查表（跨机器永久防复发）

| # | 踩过的真实坑 | 根治方案（必须遵守） |
|---|---|---|
| 1 | Windows 裸调 `python` 触发微软商店空壳闪退 | 一律 `uv run --python 3.12 --with <deps> python ...` |
| 2 | Python 调 `["gh", ...]` 找不到 `.CMD` 垫片 | 使用 `shutil.which("gh") or "gh"` |
| 3 | PowerShell 5.1 执行 `&&` / `||` 报语法错 | 改用 `;` 并判断 `$LASTEXITCODE -eq 0` |
| 4 | PowerShell 拦截 `lark-cli.ps1` 执行策略 | 一律调用 `lark-cli.cmd` |
| 5 | `lark-cli.cmd` 命令行参数里的 `&` 被批处理截断 | 传 `--data -` 走 stdin，并对 base JSON 中的 `&` 转义 |
| 6 | GitHub REST API `watchers_count` 是 Stars 假别名 | 必须单仓 GET 取 `subscribers_count` |
| 7 | GitHub Search API 串联多个 `topic:a OR topic:b` 报 HTTP 422 | 每条搜索只放单个 `topic:` 或用关键词 `OR` |
| 8 | Windows `git push` 报 `schannel: SEC_E_UNTRUSTED_ROOT` | 仓内执行 `git config --local http.sslBackend openssl` |
| 9 | WebGL1 对非 2 的幂（NPOT 如 `768×384`）贴图设 `REPEAT` 黑屏 | 所有星球贴图强制转为 POT（`1024×512` / `512×256`） |
| 10 | Flexbox 中 `canvas` 用自身 `getBoundingClientRect()` 导致高度正反馈无限撑高 | 容器 `overflow:hidden; min-height:0; height:100%`，`canvas` `position:absolute; inset:0`，`resize()` 读父容器宽高 |
| 11 | 珠峰 DEM 跨瓦片边界高程截断 / Sentinel-2 瓦片半黑 | 固定单瓦片 `BBOX_WGS84=[86.82, 27.88, 86.99, 27.998]` + 筛选 `valid_ratio >= 0.99` |
| 12 | `rasterio` / `imageio-ffmpeg` 默认 PyPI 下载超时 | 先设 `$env:UV_DEFAULT_INDEX="https://pypi.tuna.tsinghua.edu.cn/simple"` |
| 13 | Windows 下 `subprocess.run(..., text=True)` 遇中文 GBK 报错抛 `UnicodeDecodeError` | 调外部 CLI 一律显式传 `encoding="utf-8", errors="replace"` |
| 14 | 新电脑临时 `gh.cmd` 垫片调 `curl.exe` 报 `schannel: SEC_E_UNTRUSTED_ROOT` | 安装系统级 `GitHub.cli` (`gh.exe`)，脚本经 `resolve_gh_exe()` 优先定位原生 `gh.exe` |
