# 🖥️ 换机迁移与台式机一键复刻落地指南

> **适用场景**：把笔记本（手提电脑）上已经建设完毕的 **`多维空间维度探索`** 专项完整迁移到台式机（或任意新电脑），让新电脑上的 **Antigravity 新对话窗口** 100% 继承本专项的全部规则、技能、视觉审美、数据红线、三端同步链路与排坑经验，稳定达到与原窗口完全一致的输出水准！

---

## 一、快速了解本专项核心资产（30 秒速览）

| 入口文件 | 它是干什么的 | 怎么直接用 |
|---|---|---|
| [`README.md`](README.md) | 专项总驾驶舱与目录总览 | 在 Obsidian / GitHub / 编辑器中首先打开它 |
| [`AGENTS.md`](AGENTS.md) | 本专项常驻工程规则（Antigravity 打开本目录自动加载） | 无需手工操作，Agent 自动遵守 |
| [`.agents/skills/multidim-space-explorer/SKILL.md`](.agents/skills/multidim-space-explorer/SKILL.md) | 本专项核心技能包（含全部脚本命令、动效红线与 12 条避坑表） | Antigravity 自动发现并按需激活 |
| [`04_维度交互演示/index.html`](04_维度交互演示/index.html) | 全谱系 15 维动态科普演播厅 v4.0（0D→∞D，含语音旁白与连播大片） | 断网双击直接用浏览器打开 |
| [`05_MVP实战工坊/MVP3_银河系3D与CPU光追黑洞/宇宙全尺度漫游_地球到可观测宇宙.html`](05_MVP实战工坊/MVP3_银河系3D与CPU光追黑洞/宇宙全尺度漫游_地球到可观测宇宙.html) | WebGL 真实 NASA 地球/月球/太阳/八大行星→Gaia 3,500 真星→银河系→930 亿光年宇宙网 | 断网双击直接用浏览器打开 |
| [`05_MVP实战工坊/MVP1_4D超立方体动画/MVP1_4D立体剧场_8胞展开与多胞体.html`](05_MVP实战工坊/MVP1_4D超立方体动画/MVP1_4D立体剧场_8胞展开与多胞体.html) | 4D 多胞体 / 8 胞达利十字展开 / 3D 切片器三幕自动连播剧场 | 断网双击直接用浏览器打开 |
| [`05_MVP实战工坊/MVP2_地球卫星与3D地形数字孪生/珠峰_3D卫星数字孪生.html`](05_MVP实战工坊/MVP2_地球卫星与3D地形数字孪生/珠峰_3D卫星数字孪生.html) | 珠峰 30m DEM × Sentinel-2 真实 3D 数字孪生（日照金山延时大片 + 5 地标 + 海拔剖面） | 断网双击直接用浏览器打开 |
| [`02_GitHub_宇宙地球与多维空间探索_全周期宝库全景图.xlsx`](02_GitHub_宇宙地球与多维空间探索_全周期宝库全景图.xlsx) | 7-Sheet 150 个实测核验 GitHub 开源宝库全景 Excel（310 公式） | Excel / WPS 直接打开 |
| [`一键刷新.bat`](一键刷新.bat) | 每季度刷新星标、重编 Excel、跑 6 项门禁的一键批处理 | 双击运行 |

---

## 二、把项目从笔记本搬到台式机（两种方式任选其一）

### 方式 A（最推荐 · 零遗漏）：直接拷贝整个文件夹
1. 把笔记本上的整个文件夹：
   `D:\Antigravity的项目工作存放文件夹\多维空间维度探索`
   通过 U 盘 / 移动硬盘 / 局域网共享 / 网盘，**完整复制**到台式机对应的 Antigravity 工作文件夹下（台式机实装路径：`D:\Antigravity工作文档\多维空间维度探索`；所有脚本均基于相对路径自适应，双机无缝切换）。
2. **最大优势**：不仅包含公开仓库内容，还会一并带走未进 GitHub 的 3 个本地私有/大文件资产：
   - `raw/feishu-sync-state.json`（飞书知识空间与多维表格的幂等节点映射，带上它就能直接无缝同步到原飞书库，不会重复建空间！）
   - `05_MVP实战工坊/MVP1_4D超立方体动画/4D_超立方体双旋转与截面_1080p.mp4`（19.5 MB 高清视频，也可随时在 GitHub Release `v1.0` 重新下载）
   - `05_MVP实战工坊/MVP2_地球卫星与3D地形数字孪生/everest_real_cache.npz`（珠峰真实卫星本地缓存，重编网页只需 1 秒）

### 方式 B（纯 Git 克隆 + 补 1 个小文件）
1. 在台式机目标目录运行：
   ```powershell
   git clone https://github.com/baklarlren-maker/multidim-space-explorer.git 多维空间维度探索
   cd 多维空间维度探索
   git config --local http.sslBackend openssl
   ```
2. 如需继续同步到你现有的飞书私有知识库（不重复建库），仅需把笔记本里的 `raw/feishu-sync-state.json` 单独复制到台式机同路径即可。

---

## 三、台式机首次运行环境检查（2 分钟）

在台式机确保以下 4 项工具就绪（交付端 HTML 继续保持 2G 核显 60fps 通用；台式机离线科学渲染可按需调用 RTX 5070 Ti 16GB CUDA 加速）：
1. **Python 工具链 `uv`**（必装）：`uv --version`
2. **Git & 原生 GitHub CLI**：`git --version`；`winget install --id GitHub.cli -e` 安装原生 `gh.exe`（规避 Windows `curl.exe` Schannel TLS 证书拦截），`gh auth status`（未登录则 `gh auth login --web -h github.com -p https` 登录 `baklarlren-maker`）
3. **飞书官方 CLI（`@larksuite/cli`）**：`npm install -g @larksuite/cli`；首次运行 `lark-cli.cmd config init --new` 与 `lark-cli.cmd auth login --recommend` 扫码授权，通过 `lark-cli.cmd auth status` 核验
4. **Obsidian（本地双链阅读）**：若台式机装了 Obsidian，让 Antigravity 跑一次 `uv run --python 3.12 python scripts/register_obsidian.py` 即可自动备份并注册为独立 Vault。

---

## 四、给台式机 Antigravity 新窗口的「一键复刻初始化提示词」

> **操作方法**：在台式机打开 Antigravity → **打开工作区文件夹**指向你放好的 `多维空间维度探索` 文件夹（或者新开窗口）→ 直接复制粘贴下方整段提示词发给它！

```markdown
你现在接管的是我的专项项目【多维空间维度探索】。
本项目的唯一专属文件夹路径是：【请核对并替换为台式机实际路径，如 D:\Antigravity的项目工作存放文件夹\多维空间维度探索】

请你立刻执行以下冷启动接管流程（不要跳过任何一步）：
1. 完整读取本目录根目录的 `AGENTS.md`（常驻规则）、`.agents/skills/multidim-space-explorer/SKILL.md`（专项完整技能与 12 条避坑手册）以及 `README.md`，严格内化并终身遵守本项目的所有红线：
   - 严格项目隔离：一切读写与产物只落盘在本专项文件夹内，绝不混入其他项目。
   - 数据零编造：GitHub Stars/Forks/Watchers（必须取 `subscribers_count`）、科学实验约束、NASA/ESA 天文与遥感数据 100% 实测核验。
   - Python 一律走 `uv run --python 3.12 --with <依赖> python ...`（PowerShell 5.1 禁 `&&`），绝不裸调 `python`。
   - 可视化交付红线：离线零 CDN 单文件、开机即播 60fps 动效（含字幕/进度条/语音旁白/滑块同步）、星球必须用真实 NASA Power-of-Two WebGL 贴图（严禁简陋色块）、改完必须浏览器实操 0 报错并截屏肉眼复核。
   - 隐私红线：`raw/feishu-sync-state.json`、`*.mp4`、`*.npz` 永不推送到公开 GitHub。

2. 在本目录下执行一次新机环境与项目体检：
   - 检查 `uv`、`git`、`gh auth status`、`lark-cli.cmd auth status` 及 `raw/feishu-sync-state.json` 是否存在；
   - 确认本地 Git 仓库 `http.sslBackend` 已设为 `openssl`（避免 Windows push TLS 报错）；
   - 如本机已安装 Obsidian，运行 `uv run --python 3.12 python scripts/register_obsidian.py` 绑定本库；
   - 运行 `uv run --python 3.12 --with pyyaml python scripts/lint_vault.py` 和 `uv run --python 3.12 --with openpyxl python scripts/verify_excel.py` 确认全部绿灯。

3. 体检完成后，用简洁表格向我汇报当前台式机的就绪状态（哪些已通、哪些只需我扫码登录一次 `gh` 或 `lark-cli`），然后等待我下达本专项的下一步探索或开发任务！
```
