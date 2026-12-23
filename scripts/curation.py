#!/usr/bin/env python3
"""
总策展数据汇聚中心：
- CORE_REPOS: 115 个精选核心仓库（方向 4 多维空间 34 库加权深挖）
- AWESOME_REPOS: 16 个精选 Awesome 清单与开放数据 SDK（Sheet 03 上半表，100% API 实测）
- OPEN_DATA_PORTALS: 12 个全球免费开放科学数据/星表/API 官方门户（Sheet 03 下半表）
- PRACTICAL_FORMULAS: 25 条可直接复制的 GitHub 进阶检索公式（Sheet 04）
- KEYWORD_MATRIX: 7 大方向中英学术词与 GitHub Topic 矩阵（Sheet 04）
- SEARCH_TIPS: 6 大高阶情报挖掘技巧（Sheet 04）
- PIPELINES_DATA: 5 大端到端闭环工作流（Sheet 05）
- EXPLORATION_ROUTES: 4 条不同目标推荐上手组合路线（Sheet 01）
"""

from __future__ import annotations

from typing import Any

from curation_repos_a import D1, D2, D3, REPOS_PART_A
from curation_repos_b import D4, D5, D6, D7, REPOS_PART_B
from curation_repos_c import REPOS_PART_C

DIRECTIONS_ORDER: list[str] = [D1, D2, D3, D4, D5, D6, D7]

CORE_REPOS: list[dict[str, Any]] = REPOS_PART_A + REPOS_PART_B + REPOS_PART_C

# ==============================================================================
# Sheet 03 Part A: 精选 Awesome 导航总库与数据 SDK（100% 经 API 核验）
# ==============================================================================
AWESOME_REPOS: list[dict[str, Any]] = [
    {
        "repo": "rossant/awesome-math",
        "domain": "数学 / 高维几何 / 拓扑",
        "summary": "全球星标最高的数学资源总索引，覆盖拓扑学、微分几何、黎曼几何、分形、数学动画与免费权威教材。",
        "mining_value": "已接入 discover.py 递归解析；重点检索其 Geometry / Topology / Visualization 章节顺藤摸瓜找新数学引擎。",
    },
    {
        "repo": "satellite-image-deep-learning/techniques",
        "domain": "GeoAI / 遥感深度学习",
        "summary": "卫星与航拍影像深度学习技术全景索引，涵盖分割、变化检测、SAR 雷达、高光谱与遥感基础模型。",
        "mining_value": "极佳的 AI+地球观测雷达源；按年度追踪新增的基础模型仓库（如 Prithvi / Clay / TerraTorch）。",
    },
    {
        "repo": "sshuair/awesome-gis",
        "domain": "地球数字孪生 / GIS / 遥感",
        "summary": "涵盖桌面 GIS、Web 3D 地球引擎、遥感工具、空间数据库与开放地理数据集的综合导航清单。",
        "mining_value": "已接入 discover.py 递归解析；配合本库脚本可一键过滤掉归档死库，筛出真正高活跃地理开源工具。",
    },
    {
        "repo": "wenhwu/awesome-remote-sensing-change-detection",
        "domain": "遥感时空变化检测 AI",
        "summary": "聚焦多时相卫星影像变化检测（4D 时空地表演化）的论文、数据集与开源代码权威合集。",
        "mining_value": "研究“地球随时间维演化的地表变化检测”必查清单，含大量带权重开源仓库。",
    },
    {
        "repo": "orbitalindex/awesome-space",
        "domain": "航天 / 轨道力学 / 深空",
        "summary": "由航天周刊 Orbital Index 持续高频维护的太空开源软件、轨道力学库、卫星 API 与星表总清单。",
        "mining_value": "已接入 discover.py 递归解析；航天领域更新最勤快、含金量最高的开源雷达入口。",
    },
    {
        "repo": "Jack-bo1220/Awesome-Remote-Sensing-Foundation-Models",
        "domain": "遥感视觉与多模态基础模型",
        "summary": "专门汇总卫星遥感基础大模型（GFM）与多模态视觉语言模型（VLM）论文与代码的专题总库。",
        "mining_value": "精准追踪最新遥感大模型（SatMAE/Prithvi/SkySense 等）开源进展。",
    },
    {
        "repo": "softwareunderground/awesome-open-geoscience",
        "domain": "地球物理 / 地下三维地质",
        "summary": "聚焦地球内部物理、地震学、三维地质构造建模、海洋气象的开放科学软件总目录。",
        "mining_value": "已接入 discover.py 递归解析；从地表延伸到地球内部三维结构的跨学科补全入口。",
    },
    {
        "repo": "acgeospatial/awesome-earthobservation-code",
        "domain": "对地观测代码与实战教程",
        "summary": "面向实战的对地观测（EO）Python/R/JS 代码库、STAC 工具与免费卫星数据教程精选。",
        "mining_value": "已接入 discover.py 递归解析；大量可直接复用的云原生遥感 Notebook 与工具链入口。",
    },
    {
        "repo": "opengeos/Awesome-GEE",
        "domain": "Google Earth Engine 生态",
        "summary": "全面整理 GEE 卫星数据集、Python/JS 脚本库、教学视频与开源遥感应用的一站式导航。",
        "mining_value": "配 `geemap` 使用，可快速找到全球任意专题（冰川/水体/森林/夜光）的现成云端计算代码。",
    },
    {
        "repo": "radiantearth/stac-spec",
        "domain": "STAC 云原生时空目录标准",
        "summary": "国际通用的时空资产目录规范仓库，链接了全球所有兼容 STAC 的开放卫星目录与工具生态。",
        "mining_value": "通过其生态系统页面可直达全球数十个免费开放卫星 STAC 端点与读写客户端。",
    },
    {
        "repo": "opengeos/geospatial-data-catalogs",
        "domain": "全球免费开放地理数据集目录",
        "summary": "结构化索引托管在 AWS、Google Earth Engine、微软 Planetary Computer 与 NASA 上的免费公开地理数据集。",
        "mining_value": "找免费全球高程 DEM、卫星影像与气候数据时，先查此表即可直接拿到云端路径。",
    },
    {
        "repo": "PolyX-Research/Awesome-Remote-Sensing-Agents",
        "domain": "遥感 AI 智能体前沿",
        "summary": "2026 前沿交叉专题——汇总将大语言模型/多模态 Agent 引入卫星遥感解译与地理空间规划的开源研究。",
        "mining_value": "极佳的新兴交叉赛道风向标，可顺藤摸瓜跟踪 GeoAI Agent 开源工具。",
    },
    {
        "repo": "worldbench/awesome-3d-4d-world-models",
        "domain": "3D / 4D 世界模型前沿",
        "summary": "TPAMI 2026 综述官方总库，系统整理 3D 与 4D 时空世界模型、动态空间生成与时空物理理解开源代码。",
        "mining_value": "极高价值的 4D 世界模型雷达源，实时追踪 2026 最新空间大模型开源进展。",
    },
    {
        "repo": "nasa/api-docs",
        "domain": "NASA 官方开放 API 门户源码",
        "summary": "api.nasa.gov 官方文档仓库，覆盖每日天文一图 APOD、近地小行星 NeoWs、火星车实拍图、太空天气 DONKI 等。",
        "mining_value": "免费申请 API Key 后即可用十几行 Python 接入 NASA 官方实时太空数据流。",
    },
    {
        "repo": "earthaccess-dev/earthaccess",
        "domain": "NASA 地球数据官方 Python SDK",
        "summary": "3 行 Python 认证并流式打开 NASA 全系列卫星、极地冰盖、大气海洋与高光谱遥感数据集。",
        "mining_value": "取代传统繁琐网页下载，是 NASA 地球科学自动化数据管线的核心引擎。",
    },
    {
        "repo": "stac-utils/pystac-client",
        "domain": "全球 STAC 卫星目录统一客户端",
        "summary": "一套标准 Python/CLI 语法查询微软 Planetary Computer、AWS Earth Search、USGS 等全球开放卫星库。",
        "mining_value": "免账号即可流式按需检索全球无云卫星影像，极适合做定时变化监测脚本。",
    },
    {
        "repo": "microsoft/planetary-computer-sdk-for-python",
        "domain": "微软免费 PB 级开放地球数据 SDK",
        "summary": "一行代码对 Azure 上托管的 PB 级免费开放卫星、30 米 DEM、气候数据自动签名直读。",
        "mining_value": "个人零账号、零本地大硬盘即可跑通全球遥感+3D 地形闭环的最佳数据燃料库。",
    },
]

# ==============================================================================
# Sheet 03 Part B: 全球顶级免费开放科学数据源与官方门户（零编造，仅收真实官方入口）
# ==============================================================================
OPEN_DATA_PORTALS: list[dict[str, str]] = [
    {
        "name": "NASA Open APIs (api.nasa.gov)",
        "url": "https://api.nasa.gov/",
        "org": "NASA",
        "domain": "天文图像 / 近地小行星 / 火星 / 空间天气",
        "format": "JSON / JPEG / GeoJSON",
        "access": "免费（申请免费 Key，DEMO_KEY 可直接试）",
        "protocol": "REST API",
        "python_lib": "requests / earthaccess",
        "desc": "提供每日天文图 APOD、近地小行星轨道 NeoWs、火星车实拍图、太阳耀斑 DONKI、地球自然事件 EONET 等十余个官方实时接口。",
        "use_case": "制作个人太空日报看板、近地小行星飞掠 3D 演示、自动化科普素材抓取。",
    },
    {
        "name": "ESA Gaia Archive（银河系十亿恒星三维星表）",
        "url": "https://gea.esac.esa.int/archive/",
        "org": "欧洲航天局 ESA",
        "domain": "银河系三维恒星位置 / 视差 / 自行 / 光谱",
        "format": "FITS / VOTable / CSV / Parquet",
        "access": "完全免费开放（无需注册即可查询）",
        "protocol": "IVOA TAP / ADQL (类 SQL)",
        "python_lib": "astropy/astroquery (astroquery.gaia)",
        "desc": "人类迄今最精密的银河系三维星图（Gaia DR3 含逾 18 亿颗恒星的精确位置、距离与三维速度矢量）。",
        "use_case": "用 Python 拉取太阳周边 10 万颗真实恒星，放进 Three.js/PyVista/Potree 打造真实银河系 3D 漫游！",
    },
    {
        "name": "NASA/JPL Horizons 系统（太阳系高精度星历）",
        "url": "https://ssd.jpl.nasa.gov/horizons/",
        "org": "NASA JPL",
        "domain": "太阳系行星 / 卫星 / 小行星 / 深空探测器精确轨道",
        "format": "文本星历 / 状态矢量 / JSON API",
        "access": "完全免费开放（免注册）",
        "protocol": "REST API / Telnet / Email",
        "python_lib": "astropy/astroquery (Horizons), hannorein/rebound",
        "desc": "喷气推进实验室权威太阳系动力学服务，提供行星、130 万+ 小行星及旅行者号/韦伯等探测器任意时刻高精度三维坐标速度。",
        "use_case": "给 REBOUND N 体模拟或 Spacekit 3D 太阳系注入 100% 真实的初始位置和速度。",
    },
    {
        "name": "Microsoft Planetary Computer Data Catalog",
        "url": "https://planetarycomputer.microsoft.com/catalog",
        "org": "Microsoft",
        "domain": "全球哨兵/陆地卫星 / 30m DEM / ERA5 气候",
        "format": "COG (GeoTIFF) / Zarr / GeoParquet",
        "access": "完全免费开放（检索与读取免账号）",
        "protocol": "STAC API + SAS Token",
        "python_lib": "pystac-client + planetary-computer + rasterio",
        "desc": "云原生托管 PB 级 Sentinel-2、Landsat、Copernicus 30m 全球地形、土地覆盖与气象数据，支持按经纬度窗口流式只读局部。",
        "use_case": "零账号、零整图下载，3 分钟跑通全球任意角落最新高清卫星图与 3D 地形渲染。",
    },
    {
        "name": "GWOSC 引力波开放科学中心",
        "url": "https://gwosc.org/",
        "org": "LIGO / Virgo / KAGRA",
        "domain": "真实黑洞/中子星并合引力波时空应变数据",
        "format": "HDF5 / GWF / JSON",
        "access": "完全免费开放（免注册）",
        "protocol": "REST API / HTTP",
        "python_lib": "gwpy/gwpy, bilby-dev/bilby",
        "desc": "公开所有已确认引力波事件（含 GW150914 首例黑洞并合、GW170817 双中子星并合）的原始探测器激光干涉时间序列。",
        "use_case": "亲手在本地画出黑洞碰撞时空涟漪的啁啾（Chirp）时频图，并验证本手册提到的 GW170817 4D 时空维度观测。",
    },
    {
        "name": "NASA MAST（哈勃 / 韦伯 JWST / TESS 档案馆）",
        "url": "https://mast.stsci.edu/",
        "org": "NASA / STScI",
        "domain": "JWST 韦伯 / 哈勃 / 开普勒 / TESS 深空观测",
        "format": "FITS / ASDF",
        "access": "公开观测数据完全免费",
        "protocol": "IVOA TAP / REST API",
        "python_lib": "astropy/astroquery (Mast), lightkurve/lightkurve",
        "desc": "空间望远镜研究所运营的光学/紫外/近红外深空档案，免费开放韦伯太空望远镜真实原始观测图像与 TESS 系外行星测光数据。",
        "use_case": "拉取韦伯望远镜原始多波段 FITS 自行合成假彩色深空大图，或用 lightkurve 复现系外行星发现。",
    },
    {
        "name": "ESA Copernicus Data Space Ecosystem",
        "url": "https://dataspace.copernicus.eu/",
        "org": "欧洲航天局 ESA / 欧盟",
        "domain": "Sentinel-1/2/3/5P 全球光学、雷达与大气卫星",
        "format": "SAFE / COG / NetCDF",
        "access": "免费（需注册免费账号）",
        "protocol": "STAC / OData / openEO / Sentinel Hub API",
        "python_lib": "sentinelhub-py / pystac-client",
        "desc": "欧空局全新一代哥白尼地球观测数据生态，全球 10 米分辨率光学卫星每 5 天重访一次地球全部陆地，全量免费开放。",
        "use_case": "长期跟踪家乡/冰川/火山/城市地表变化，结合 SAR 雷达穿云监测洪水。",
    },
    {
        "name": "USGS EarthExplorer & 3DEP",
        "url": "https://earthexplorer.usgs.gov/",
        "org": "美国地质调查局 USGS",
        "domain": "1972 至今全历史 Landsat / SRTM 全球高程 / 地震目录",
        "format": "GeoTIFF / LAZ / GeoJSON",
        "access": "免费（下载需免费注册；地震 API 免注册）",
        "protocol": "M2M API / STAC / GeoJSON Feed",
        "python_lib": "pystac-client / rasterio / geopandas",
        "desc": "拥有跨越半个世纪的 Landsat 连续地球档案与实时全球地震 GeoJSON 接口（earthquake.usgs.gov）。",
        "use_case": "实时拉取全球 30 天地震带分布放入 Kepler.gl/Cesium 做 3D 板块构造可视化。",
    },
    {
        "name": "CelesTrak（全球在轨卫星实时轨道根数）",
        "url": "https://celestrak.org/",
        "org": "CelesTrak",
        "domain": "国际空间站 / 星链 / 气象卫星 / 太空碎片轨道",
        "format": "TLE / OMM (JSON/XML/CSV)",
        "access": "完全免费开放（免注册，注意礼貌缓存频率）",
        "protocol": "HTTP REST (GP Data Query)",
        "python_lib": "skyfielders/python-skyfield, shashwatak/satellite-js",
        "desc": "全球最权威的公开在轨人造卫星轨道根数镜像与聚合源，实时更新星链、中国空间站（CSS/天宫）、ISS 及数万颗卫星参数。",
        "use_case": "驱动本地 Cesium/KeepTrack/Skyfield 实时绘制中国空间站与全球卫星 3D 轨道与过境预测。",
    },
    {
        "name": "STAC Index（全球开放 STAC 遥感目录导航站）",
        "url": "https://stacindex.org/",
        "org": "Radiant Earth / STAC 社区",
        "domain": "全球 100+ 开放卫星/地形/行星 STAC API 总导航",
        "format": "STAC JSON API",
        "access": "完全免费开放",
        "protocol": "STAC API",
        "python_lib": "stac-utils/pystac-client",
        "desc": "一站汇总全球公开 STAC 卫星目录（AWS Earth Search、NASA CMR、ESA、USGS、月球/火星行星数据等）及可用客户端。",
        "use_case": "发现各类免费高分辨率垂直遥感与行星地形开放数据源。",
    },
    {
        "name": "NASA Earthdata Search（地球观测全中心检索）",
        "url": "https://search.earthdata.nasa.gov/",
        "org": "NASA EOSDIS",
        "domain": "冰盖激光测高 / 全球降水 / 大气成分 / 高光谱",
        "format": "HDF5 / NetCDF4 / GeoTIFF",
        "access": "免费（需注册免费 Earthdata 账号）",
        "protocol": "CMR REST API / OPeNDAP / S3 Direct",
        "python_lib": "earthaccess-dev/earthaccess, pydata/xarray",
        "desc": "统一检索 NASA 全部 12 个地球科学数据中心（从极地冰川高度到全球二氧化碳 3D 浓度与海面高度异常）。",
        "use_case": "配合 earthaccess + xarray 打造全球气候与冰川 4D 时空变化分析流水线。",
    },
    {
        "name": "SDSS（斯隆数字巡天 —— 百万星系三维宇宙网）",
        "url": "https://skyserver.sdss.org/",
        "org": "SDSS Collaboration",
        "domain": "数百万河外星系三维红移分布与光谱",
        "format": "FITS / CSV / JSON",
        "access": "完全免费开放",
        "protocol": "SQL Web API / SciServer",
        "python_lib": "astropy/astroquery (SDSS), pyvista/pyvista",
        "desc": "绘制了迄今最壮观的河外星系三维大尺度“宇宙纤维网”分布，包含数百万个星系的赤经、赤纬、红移距离与高清多波段影像。",
        "use_case": "拉取 50 万个真实星系红移坐标，用 PyVista/Three.js 渲染宇宙大尺度纤维网并用 GUDHI/Ripser 探测宇宙空洞拓扑！",
    },
]

# ==============================================================================
# Sheet 04 Part A: 25 条可直接复制的 GitHub 进阶检索公式（已实测零 422 语法！）
# ==============================================================================
PRACTICAL_FORMULAS: list[dict[str, str]] = [
    {"dir": D4, "formula": "4d raymarching OR 4d engine OR tesseract OR hypercube stars:>150 archived:false", "meaning": "匹配标题/简介含 4D 引擎或超立方体且星标>150的非归档库", "purpose": "精准锁定四维空间实时渲染与交互引擎", "expected": "4D 游戏引擎、4D SDF 光线步进器、超立方体旋转工具"},
    {"dir": D4, "formula": "topic:4d stars:>80 archived:false", "meaning": "按官方 Topic 标签 `4d` 筛选（REST API 单 topic 写法防 422）", "purpose": "挖掘垂直小众但质量高的四维空间专题仓库", "expected": "4D 数学可视化、4D 物理实验、4D 高斯泼溅"},
    {"dir": D4, "formula": "non-euclidean OR hyperbolic geometry rendering OR raymarching stars:>150 archived:false", "meaning": "联合检索非欧几何与双曲空间渲染算法", "purpose": "发掘双曲/球面/传送门非欧空间引擎", "expected": "NonEuclidean 传送门引擎、庞加莱圆盘、3D 双曲空间 H³"},
    {"dir": D4, "formula": "topic:non-euclidean stars:>50 archived:false", "meaning": "按 `non-euclidean` 专题标签低阈值深挖垂直黑马", "purpose": "不错过星标不高但技术独特的非欧实验仓库", "expected": "非欧 VR 体验、双曲镶嵌生成器、弯曲空间迷宫"},
    {"dir": D4, "formula": "black hole raytracer OR general relativity geodesic visualization stars:>150 archived:false", "meaning": "组合黑洞光线追踪与广义相对论测地线可视化关键词", "purpose": "筛选高画质时空弯曲与黑洞仿真开源库", "expected": "OpenGL/WebGL/Python 黑洞光线追踪器、时空凹陷演示"},
    {"dir": D4, "formula": "topic:general-relativity stars:>100 archived:false", "meaning": "按广义相对论主题标签筛选活跃科研与科普库", "purpose": "查找数值相对论、度规张量与引力波分析库", "expected": "EinsteinPy、黑洞微扰工具箱、张量符号计算库"},
    {"dir": D4, "formula": "topological data analysis OR persistent homology OR riemannian manifold stars:>200 archived:false", "meaning": "锁定拓扑数据分析(TDA)、持续同调与黎曼流形统计", "purpose": "发掘高维数据“洞”探测与非欧流形机器学习库", "expected": "Ripser、GUDHI、Geomstats、Giotto-TDA"},
    {"dir": D4, "formula": "topic:fractal stars:>500 archived:false", "meaning": "高星门槛筛选成熟稳定的分形几何渲染与探索软件", "purpose": "寻找支持 3D/4D 分形与实时深度缩放的标杆项目", "expected": "Mandelbulber2、XaoS、3D 分形光线步进器"},
    {"dir": D4, "formula": "geometric algebra OR clifford algebra visualization stars:>150 archived:false", "meaning": "挖掘几何代数/克利福德代数高维统一计算与可视化库", "purpose": "掌握打通 3D/4D/相对论时空与非欧的统一数学语言工具", "expected": "ganja.js、clifford、PGA/CGA 交互演示库"},
    {"dir": D4, "formula": "dimensionality reduction visualization manifold UMAP OR t-SNE stars:>1000 archived:false", "meaning": "高星筛选百万级高维嵌入空间流形降维与可视化神器", "purpose": "把成百上千维数据/AI 向量变成可交互星云图谱", "expected": "UMAP、openTSNE、PaCMAP、Apple Embedding Atlas"},
    {"dir": D4, "formula": "manim OR mathematical animation 3d OR 4d stars:>200 pushed:>=2025-01-01 archived:false", "meaning": "限定 2025 年以来持续活跃的数学动画与插件生态", "purpose": "发现 Manim 新晋物理/高维扩展插件与现代动画引擎", "expected": "Manim 物理插件、Motion Canvas 扩展、数学教学动画"},
    {"dir": D1, "formula": "topic:astronomy stars:>400 pushed:>=2025-01-01 archived:false", "meaning": "按天文主题标签 + 近一年活跃度筛选核心主力项目", "purpose": "锁定现代天文观测、星表处理与天文馆渲染标杆", "expected": "Astropy、Stellarium、SunPy、Astroquery"},
    {"dir": D1, "formula": "n-body simulation OR gravitational waves OR exoplanet python stars:>200 archived:false", "meaning": "组合 N 体引力、引力波与系外行星三大硬核天文子赛道", "purpose": "挖掘可直接用真实 NASA/LIGO 数据上手的物理库", "expected": "REBOUND、GWpy、Lightkurve、Bilby"},
    {"dir": D1, "formula": "planetarium OR star catalog OR sky map 3d stars:>300 archived:false", "meaning": "聚焦 3D 星空渲染、星图与天文馆级视觉交互软件", "purpose": "寻找直观建立宇宙三维宏观空间感的交互软件", "expected": "Stellarium、WorldWideTelescope、3D 星图前端"},
    {"dir": D2, "formula": "topic:orbital-mechanics stars:>100 archived:false", "meaning": "深挖垂直专业领域：轨道力学与航天动力学开源库", "purpose": "找到高精度数值外推、轨道优化与深空任务引擎", "expected": "Nyx、Orekit、Basilisk、PyKEP、Hapsira"},
    {"dir": D2, "formula": "satellite tracking sgp4 OR tle visualization 3d stars:>200 archived:false", "meaning": "围绕 SGP4/TLE 卫星实时追踪与 3D 轨道可视化检索", "purpose": "构建实时卫星态势感知与过境预测工作流", "expected": "KeepTrack.space、satellite-js、Skyfield、python-sgp4"},
    {"dir": D2, "formula": "solar system 3d simulation OR universe explorer webgl stars:>300 archived:false", "meaning": "聚焦浏览器 WebGL 太阳系与宇宙 3D 交互漫游", "purpose": "寻找开箱可体验、源码易改的 Web 宇宙漫游样板", "expected": "Solar-Wanderer、Spacekit、OpenSpace、Celestia"},
    {"dir": D3, "formula": "topic:3d-tiles stars:>150 pushed:>=2025-01-01 archived:false", "meaning": "围绕 OGC 3D Tiles 开放标准筛选活跃数字孪生工具", "purpose": "发掘大规模三维城市、点云与实景三维流式引擎", "expected": "CesiumJS、3d-tiles 规范、切片转换器"},
    {"dir": D3, "formula": "topic:remote-sensing python stars:>400 pushed:>=2025-01-01 archived:false", "meaning": "限定 Python 语言 + 近期活跃的卫星遥感核心库", "purpose": "构建现代化纯 Python 遥感解译与云原生分析管线", "expected": "geemap、leafmap、rasterio、TorchGeo、GeoAI"},
    {"dir": D3, "formula": "climate model OR ocean simulation OR global terrain visualization stars:>300 archived:false", "meaning": "拓展地球数字孪生至海洋、大气流体与全球地形模拟", "purpose": "发现气候与地球物理流体动力学数值仿真引擎", "expected": "Oceananigans.jl、MetPy、BlenderGIS、ClimaAtmos"},
    {"dir": D5, "formula": "topic:scientific-visualization stars:>500 pushed:>=2025-01-01 archived:false", "meaning": "筛选高星且持续维护的跨学科科学 3D/N 维可视化引擎", "purpose": "寻找体渲染、等值面、流线与多维体素浏览器", "expected": "PyVista、VTK、ParaView、Napari、VisPy"},
    {"dir": D5, "formula": "procedural planet OR procedural universe rendering webgl OR rust stars:>300 archived:false", "meaning": "定向挖掘程序化星球/大气散射/宇宙地形生成源码", "purpose": "学习四叉树 LOD 星球地表与实时大气渲染算法", "expected": "WebGL/Rust 程序化行星引擎、大气散射 Shader"},
    {"dir": D6, "formula": "earth observation foundation model OR weather forecasting ai OR geospatial deep learning stars:>300 pushed:>=2025-01-01 archived:false", "meaning": "精准捕获 2025~2026 最前沿 GeoAI 与全球气象大模型", "purpose": "紧跟 AI4Earth 范式变革（GraphCast/Aurora/Prithvi）", "expected": "WeatherNext、Earth2Studio、Aurora、TerraTorch、SamGeo"},
    {"dir": D6, "formula": "astronomy machine learning OR astrophysics foundation model stars:>150 archived:false", "meaning": "低星门槛深挖前沿小众赛道：AI + 天体物理基础模型", "purpose": "发掘天文多模态嵌入、星系分类与物理仿真数据集", "expected": "AstroCLIP、The Well、天文异常检测 AI 工具"},
    {"dir": D7, "formula": "topic:stac stars:>120 archived:false", "meaning": "围绕云原生时空目录标准 STAC 挖掘工具链与数据客户端", "purpose": "打通全球免费卫星与行星开放数据的自动化检索入口", "expected": "pystac、pystac-client、Planetary Computer SDK、odc-stac"},
]

# ==============================================================================
# Sheet 04 Part B: 7 大方向扩展关键词矩阵
# ==============================================================================
KEYWORD_MATRIX: list[dict[str, str]] = [
    {
        "dir": D1,
        "cn": "天文观测、天体物理、星表巡天、N体引力、引力波、系外行星、宇宙微波背景、银河系动力学",
        "en": "astrophysics, astronomy, star catalog, n-body simulation, gravitational waves, exoplanet, planetarium, lightcurve",
        "academic": "FITS, WCS, HEALPix, MCMC, ADQL, IVOA TAP, Boltzmann solver, ΛCDM, VLBI, transit photometry",
        "topics": "astronomy, astrophysics, cosmology, gravitational-waves, exoplanets, n-body, astropy",
    },
    {
        "dir": D2,
        "cn": "太阳系漫游、轨道动力学、卫星追踪、深空探测、引力弹弓、火箭弹道、航天任务控制、星历计算",
        "en": "orbital mechanics, astrodynamics, satellite tracking, solar system 3d, rocket simulation, flight software, mission control",
        "academic": "SGP4, TLE, OMM, NASA SPICE, JPL DE440, Lambert problem, 6-DOF, ADCS/GNC, cislunar, J2000",
        "topics": "orbital-mechanics, astrodynamics, spaceflight, satellite-tracking, sgp4, cubesat, nasa",
    },
    {
        "dir": D3,
        "cn": "地球数字孪生、三维地球、卫星遥感、对地观测、高程地形、海洋大气模拟、空间大数据、时空可视化",
        "en": "3d globe, digital twin, remote sensing, earth observation, geospatial, vector tiles, 3d terrain, climate simulation",
        "academic": "WGS84, 3D Tiles, COG, GeoParquet, NetCDF, Zarr, NDVI, SAR, DEM/DSM, Hilbert/H3 spatial index",
        "topics": "cesium, 3d-tiles, gis, remote-sensing, earth-observation, geospatial, digital-twin, xarray",
    },
    {
        "dir": D4,
        "cn": "多维空间、四维超立方体、高维几何、非欧空间、双曲几何、庞加莱圆盘、时空弯曲、黑洞光线追踪、流形拓扑、分形维、数学动画、高维降维",
        "en": "4d engine, hypercube, tesseract, non-euclidean, hyperbolic geometry, black hole raytracer, fractal, manifold, math animation, embedding visualization",
        "academic": "SO(4), Schläfli polytope, Minkowski spacetime, Schwarzschild/Kerr geodesic, Clifford/Geometric Algebra, Calabi-Yau, Persistent Homology (TDA), Betti numbers, Hausdorff dimension, Riemannian manifold, UMAP",
        "topics": "4d, hypercube, non-euclidean, hyperbolic-geometry, general-relativity, black-hole, fractal, topological-data-analysis, geometric-algebra, manim, dimensionality-reduction",
    },
    {
        "dir": D5,
        "cn": "沉浸式空间渲染、科学可视化、点云引擎、体素体渲染、程序化行星、高斯泼溅、物理仿真引擎、多维数组浏览器",
        "en": "scientific visualization, volumetric rendering, point cloud, procedural planet, gaussian splatting, webgpu, 3d engine, n-dimensional viewer",
        "academic": "Signed Distance Field (SDF), Raymarching, Octree HLOD, OpenVDB, 3DGS, WebXR, Eye-Dome Lighting, ECS",
        "topics": "scientific-visualization, threejs, webgl, webgpu, point-cloud, volumetric-rendering, gaussian-splatting, pyvista",
    },
    {
        "dir": D6,
        "cn": "遥感大模型、AI气象预报、地理空间智能、物理信息神经网络、天文机器学习、多模态地球观测",
        "en": "geoai, earth observation foundation model, ai weather forecasting, physics-informed neural network, astronomy ml, satellite segmentation",
        "academic": "Spherical GNN, Fourier Neural Operator (FNO/SFNO), Geospatial Foundation Model (GFM), Zero-shot SAM, Multimodal CLIP",
        "topics": "geoai, remote-sensing-ai, ai4science, physics-informed-neural-networks, weather-forecasting, torchgeo",
    },
    {
        "dir": D7,
        "cn": "开放科学数据、卫星目录协议、天文数据库、开源导航总库、NASA接口、欧空局数据、云原生遥感",
        "en": "awesome space, awesome math, awesome gis, open earth data, stac api, nasa api, planetary computer, earthdata",
        "academic": "STAC (SpatioTemporal Asset Catalog), Cloud Optimized GeoTIFF (COG), OGC API, IVOA, Copernicus, GWOSC",
        "topics": "stac, awesome-list, open-science, earth-data, nasa-api, planetary-computer, open-geoscience",
    },
]

# ==============================================================================
# Sheet 04 Part C: 6 大高阶挖掘技巧
# ==============================================================================
SEARCH_TIPS: list[dict[str, str]] = [
    {
        "name": "1. GitHub CLI 命令行批量挖掘与 JSON 导出",
        "cmd": 'gh search repos "non-euclidean OR 4d raymarching" --stars=">100" --archived=false --sort=stars --limit=30 --json fullName,stargazersCount,pushedAt,description',
        "principle": "直接调用已登录的 `gh` CLI 走 5000 次/小时高配额接口，把搜索结果结构化输出为 JSON/TSV 交给 Python 自动筛选。",
        "gain": "绕开网页手动翻页，3 秒抓出垂直赛道 Top 30 并直接接入脚本对比是否已收录。",
        "caveat": "注意 `gh search repos` 返回不含真实 Watchers（`subscribers_count`），必须再用 `gh api repos/{owner}/{repo}` 核验单库！",
    },
    {
        "name": "2. Awesome 清单二次递归顺藤摸瓜",
        "cmd": "GET /repos/{owner}/{repo}/readme → 正则提取全部 github.com/o/r → 批量 API 验活排序",
        "principle": "领域专家已替你人肉筛选过第一遍，但 Awesome 清单常夹杂几年前的死库；用脚本提取链接再批量查 `pushed_at` 与 `stars` 即可精准淘金。",
        "gain": "每次刷新都能从 `awesome-space` / `awesome-math` / `awesome-gis` 挖出你根本想不到关键词的隐世垂直神器。",
        "caveat": "需过滤掉 `github.com/topics/...`、`/issues` 等非仓库链接，并去重处理仓库改名重定向。",
    },
    {
        "name": "3. Dependency Graph（反向看谁依赖了基石库）",
        "cmd": "打开基石库页面 → Insights → Dependency graph → Dependents（例如查看谁依赖了 astropy / einsteinpy / pyvista / umap）",
        "principle": "几乎所有硬核细分工具都站在核心基石库的肩膀上，顺着“被依赖列表”反向追踪能直接挖出最新学术论文官方代码与黑马应用。",
        "gain": "极易挖出刚发布不久、还没被 Awesome 清单收录但星标增速极快的新锐工具。",
        "caveat": "部分仓库未开启 Dependency Graph 或把依赖写在复杂构建脚本中，需结合 GitHub Code Search 补充。",
    },
    {
        "name": "4. Topics 标签聚类横跳法",
        "cmd": "访问 https://github.com/topics/4d 或 /topics/non-euclidean 或 /topics/astrodynamics 按 Recently updated / Most stars 排序",
        "principle": "同一赛道的作者习惯给仓库打上相同的 Topic 标签；REST API 中注意不要用 `OR` 串联多个 `topic:`（会报 422），应拆分为单 topic 查询再合并去重。",
        "gain": "横向打通跨语言（Rust/C++/JS/Python）的同一前沿细分方向。",
        "caveat": "新库若作者忘记打 topic 会漏检，所以必须与正文关键词搜索交叉互补。",
    },
    {
        "name": "5. 看真实 Watchers + 半年活跃度辨真伪",
        "cmd": "gh api repos/{owner}/{repo} --jq '{stars:.stargazers_count, forks:.forks_count, real_watchers:.subscribers_count, pushed:.pushed_at}'",
        "principle": "某些营销库 Stars 虚高但 Watchers（真实订阅动态的死忠核心用户）与 Forks 极低；而科研硬核库往往 Forks/Stars 和 Watchers/Stars 比例极健康。",
        "gain": "一眼过滤“刷星/纯搬运壳子”，锁定真正被科研与工程师拿来干活的宝藏库。",
        "caveat": "切记 GitHub REST API 的 `watchers_count` 是历史遗留的 Stars 别名，真实查看数永远是 `subscribers_count`！",
    },
    {
        "name": "6. Star History 增速曲线 + 顶会论文代码追踪",
        "cmd": 'gh search repos "4D OR geospatial CVPR OR SIGGRAPH OR Nature" --created=">=2025-01-01" --sort=stars',
        "principle": "结合 `created:>=YYYY-MM-DD` 与顶级会议/期刊关键词（SIGGRAPH、CVPR、ICLR、Nature、PRL），直击最近 1 年爆发的新范式（如 4DGS、Embedding Atlas、Aurora）。",
        "gain": "提前 6~12 个月捕捉下一代技术浪潮，而非只盯着十年前的老牌高星库。",
        "caveat": "顶会学术代码常见“论文发完即断更”或重度依赖高端 CUDA 显卡，入库前务必核查硬件要求与维护状态。",
    },
]

# ==============================================================================
# Sheet 05: 5 大端到端闭环工作流（End-to-End Pipelines）
# ==============================================================================
PIPELINES_DATA: list[dict[str, str]] = [
    # --- 方案 A：宇宙/太阳系 3D 交互探索与科普展示闭环 ---
    {
        "id": "方案 A", "name": "宇宙/太阳系高颜值 3D 交互探索与科普闭环", "stage": "1. 数据获取",
        "repos": "astropy/astroquery + CelesTrak / JPL Horizons",
        "task": "拉取真实 Gaia 周边恒星三维星表（视差+赤经赤纬）、太阳系最新行星星历或中国空间站/星链实时 TLE 轨道根数。",
        "cmd": "uv run --python 3.12 --with astroquery --with skyfield python fetch_space.py",
        "output": "本地清洗后的 stars.parquet / orbits.json 真实天文数据包",
        "hardware": "纯 CPU，内存 < 1GB，秒级完成",
        "value": "彻底告别假数据演示，所有星体与轨道坐标 100% 源自 ESA/NASA 官方观测。",
    },
    {
        "id": "方案 A", "name": "宇宙/太阳系高颜值 3D 交互探索与科普闭环", "stage": "2. 物理/空间仿真",
        "repos": "skyfielders/python-skyfield + hannorein/rebound",
        "task": "用 Skyfield 精确解算任意时刻行星与卫星位置，或用 REBOUND 积分三体/太阳系百年演化轨道轨迹。",
        "cmd": "sim = rebound.Simulation(); sim.add(['Sun','Earth','Mars']); sim.integrate(6.28*10)",
        "output": "高精度 3D 时间序列轨道坐标表（ECI / 太阳系质心系）",
        "hardware": "纯 CPU，毫秒~秒级完成",
        "value": "把静态天体参数升级为严谨的物理动力学演化过程。",
    },
    {
        "id": "方案 A", "name": "宇宙/太阳系高颜值 3D 交互探索与科普闭环", "stage": "3. 多维可视化",
        "repos": "rerun-io/rerun 或 typpo/spacekit / mrdoob/three.js",
        "task": "本地研究调试用 Rerun 直接拖时间轴看 3D 动态轨道；对外科普分享导出为 Spacekit/Three.js 浏览器交互网页。",
        "cmd": "rr.log('solar/earth', rr.Points3D(positions)); # 或注入 spacekit HTML 模板",
        "output": "可拖拽缩放旋转的 3D 宇宙交互页面或 .rrd 时空录播包",
        "hardware": "2G 核显流畅 60fps 运行十万级星点",
        "value": "一次计算同时产出科研调试视图与高颜值网页/科普视频素材。",
    },
    {
        "id": "方案 A", "name": "宇宙/太阳系高颜值 3D 交互探索与科普闭环", "stage": "4. 交互发布/复盘",
        "repos": "CelestiaProject/Celestia + Stellarium/stellarium",
        "task": "将生成的轨道或星表与桌面天文馆软件交叉核验天象时间，录屏/截图沉淀到个人知识库或发布至博客/视频平台。",
        "cmd": "导出静态 HTML 至 GitHub Pages / 本地知识库目录归档",
        "output": "可长期访问的个人宇宙探索作品集与科普短视频",
        "hardware": "零额外算力要求",
        "value": "完成“真实观测→仿真→可视化→作品产出”全闭环，杜绝收藏吃灰。",
    },

    # --- 方案 B：地球卫星遥感 + 三维数字孪生自动拉取与可视化闭环 ---
    {
        "id": "方案 B", "name": "地球卫星遥感 + 三维数字孪生自动闭环", "stage": "1. 数据获取",
        "repos": "stac-utils/pystac-client + planetary-computer-sdk-for-python",
        "task": "零账号按经纬度框与云量 <10% 自动检索全球最新 Sentinel-2 高清卫星影像与 Copernicus 30 米全球高程 DEM。",
        "cmd": "catalog = Client.open('https://planetarycomputer.microsoft.com/api/stac/v1', modifier=pc.sign_inplace)",
        "output": "已签名的云端直读 COG 影像与 DEM URL 清单（零整图下载）",
        "hardware": "零大硬盘消耗，纯流式按需读取",
        "value": "3 分钟合法免费拿到全球任意地点最新 10 米级真实卫星图。",
    },
    {
        "id": "方案 B", "name": "地球卫星遥感 + 三维数字孪生自动闭环", "stage": "2. 清洗建模",
        "repos": "rasterio/rasterio + pydata/xarray + geopandas/geopandas",
        "task": "按目标区域窗口流式裁切真彩色/近红外波段，计算植被指数 NDVI、水体变化或拼接多时相时空数据立方体。",
        "cmd": "with rasterio.open(href) as src: data = src.read(window=win)",
        "output": "清洗对齐的本地 GeoTIFF / NetCDF 专题图层与变化统计表",
        "hardware": "32G 内存 + 纯 CPU 几秒跑完城市级切片",
        "value": "把原始卫星波段转化为可量化的地表生态与地形指标。",
    },
    {
        "id": "方案 B", "name": "地球卫星遥感 + 三维数字孪生自动闭环", "stage": "3. 多维可视化",
        "repos": "opengeos/leafmap + CesiumGS/cesium (或 BlenderGIS)",
        "task": "在 Leafmap 里一键生成前后期卷帘对比地图；或将 DEM + 卫星图叠加进 CesiumJS/Blender 渲染出震撼 3D 立体山脉数字孪生。",
        "cmd": "m = leafmap.Map(); m.split_map(left_layer=t1_cog, right_layer=t2_cog); m.to_html('diff.html')",
        "output": "可交互前后对比网页 diff.html 或电影级 3D 立体地形渲染图",
        "hardware": "Leafmap/Cesium 核显丝滑；Blender 用 Eevee 快速出图",
        "value": "零门槛做出媲美专业遥感机构的地球变化数字孪生作品。",
    },
    {
        "id": "方案 B", "name": "地球卫星遥感 + 三维数字孪生自动闭环", "stage": "4. 智能升级与复盘",
        "repos": "opengeos/segment-geospatial + opengeos/geoai",
        "task": "（进阶）用 SamGeo 零样本自动提取卫星图中的水体/建筑矢量，对比不同季度面积变化自动生成 Markdown 监测报告。",
        "cmd": "sam.generate(source_tif, output='mask.tif') # 大图建议云 GPU，小图 CPU 可跑",
        "output": "带面积变化曲线与矢量边界的周期性地球变化监测档案",
        "hardware": "小切片 CPU 可跑；全域大批量建议切云端免费 Colab GPU",
        "value": "从“看卫星图”跃升为“全自动空间监测与地理洞察流水线”。",
    },

    # --- 方案 C：多维空间（4D/非欧/相对论时空）数学建模与交互动画闭环 ★核心 ---
    {
        "id": "方案 C ★", "name": "多维空间 (4D/非欧/相对论) 认知建模与动画闭环", "stage": "1. 符号建模与验证",
        "repos": "sympy/sympy + einsteinpy/einsteinpy + pygae/clifford",
        "task": "用 SymPy/Clifford 精确构造 4D 旋转子 SO(4)、超立方体/正24胞体顶点与超球截面方程；或用 EinsteinPy 求解黑洞弯曲时空测地线。",
        "cmd": "uv run --python 3.12 --with sympy --with einsteinpy python verify_4d_math.py",
        "output": "100% 数学严谨的顶点坐标、投影函数与弯曲时空测地线轨迹",
        "hardware": "纯 CPU，毫秒级完成",
        "value": "先保数学严谨再做可视化，彻底摆脱拍脑袋画伪科学示意图。",
    },
    {
        "id": "方案 C ★", "name": "多维空间 (4D/非欧/相对论) 认知建模与动画闭环", "stage": "2. 交互体验与脑内建模",
        "repos": "本目录 04_维度交互演示/index.html + enkimute/ganja.js + zenorogue/hyperrogue",
        "task": "先在离线交互页拖 6 平面滑块体验 4D 超立方/截面/双曲圆盘，再进 HyperRogue 体验 3D 双曲空间 H³，用 ganja.js 实时改代码玩几何代数。",
        "cmd": "双击 04_维度交互演示\\index.html；或打开 ganja.js 离线实验页",
        "output": "直接刻进大脑的 4D 翻转、W 截面胀缩与非欧负曲率空间体感",
        "hardware": "纯浏览器/轻量本地程序，2G 核显满帧 60fps",
        "value": "用交互体感取代死记硬背，10 分钟跨过“看不见第 4 维”的认知门槛。",
    },
    {
        "id": "方案 C ★", "name": "多维空间 (4D/非欧/相对论) 认知建模与动画闭环", "stage": "3. 多维切片与动画制片",
        "repos": "ManimCommunity/manim + napari/napari + rantonels/starless",
        "task": "用 Manim 把 0D→4D 拉伸、光锥与弯曲网格渲染成 3Blue1Brown 风格高清动画；把 4D 数学密度场丢进 Napari 拖 W 轴滑块；用 Starless CPU 光追渲染黑洞海报。",
        "cmd": "uv run --python 3.12 --with manim python -m manim -pqh tesseract_scene.py Tesseract4D",
        "output": "1080p 数学解释动画 MP4 + 4D 交互切片图 + 物理精确黑洞渲染图",
        "hardware": "Manim / Napari / Starless 全部纯 CPU+核显极度友好！",
        "value": "把脑内理解物化为极高传播价值的可视化视频与图文资产。",
    },
    {
        "id": "方案 C ★", "name": "多维空间 (4D/非欧/相对论) 认知建模与动画闭环", "stage": "4. 深度拓展与对比沉淀",
        "repos": "HackerPoet/Engine4D + buddhi1980/mandelbulber2",
        "task": "进阶用 Mandelbulber2 探索 4D 四元数分形切片，或读 Engine4D 源码实现实体 4D 场景，并将感悟持续回写至《维度认知手册》。",
        "cmd": "mandelbulber2 关键帧无头渲染 / 持续更新 01_多维空间维度认知手册.md",
        "output": "不断生长的个人多维空间知识库、代码模板与视觉作品集",
        "hardware": "Mandelbulber2 支持多核 CPU 渲染，32G 内存流畅",
        "value": "形成“理论公式→交互体感→视频产出→知识复盘”的认知飞轮。",
    },

    # --- 方案 D：高维数据流形降维与拓扑洞探测闭环 ---
    {
        "id": "方案 D", "name": "高维数据/AI 向量流形降维与拓扑探索闭环", "stage": "1. 高维数据构造与索引",
        "repos": "facebookresearch/faiss + qdrant/qdrant (或 AstroCLIP)",
        "task": "收集任意高维向量集（如 1536 维文档/知识库嵌入、天文星系光谱向量或遥感多光谱特征），构建本地 Parquet + FAISS 索引。",
        "cmd": "uv run --python 3.12 --with faiss-cpu python build_highdim_index.py",
        "output": "高维向量矩阵 embeddings.parquet 与高速近似近邻索引",
        "hardware": "32G 内存 + CPU 可轻松处理百万级高维向量",
        "value": "把抽象“数据高维空间”变成触手可及的本地实验样本。",
    },
    {
        "id": "方案 D", "name": "高维数据/AI 向量流形降维与拓扑探索闭环", "stage": "2. 高维拓扑洞诊断",
        "repos": "scikit-tda/ripser.py + GUDHI/gudhi-devel + geomstats/geomstats",
        "task": "在降维之前，先直接用 Ripser/GUDHI 在原高维空间算持久同调贝蒂数，探测是否存在隐藏环（H1）或球壳空腔（H2），防止降维失真误导。",
        "cmd": "from ripser import ripser; dgms = ripser(X, maxdim=2)['dgms']",
        "output": "高维拓扑持久图（Persistence Diagram）与非欧曲率诊断指标",
        "hardware": "纯 CPU，数千采样点秒级算完",
        "value": "真正像拓扑学家一样“不用压扁就摸清高维数据真实形状”。",
    },
    {
        "id": "方案 D", "name": "高维数据/AI 向量流形降维与拓扑探索闭环", "stage": "3. 多算法降维与百万星图",
        "repos": "lmcinnes/umap + YingfanWang/PaCMAP + apple/embedding-atlas",
        "task": "并行用 UMAP（可试双曲输出）与 PaCMAP 将高维空间压到 2D/3D，直接用苹果 Embedding Atlas 拉起百万级交互星图浏览聚类标签！",
        "cmd": "uv run --python 3.12 --with embedding-atlas embedding-atlas embeddings.parquet",
        "output": "带自动语义标签、密度等高线与联动筛选的交互式高维星图网页",
        "hardware": "纯 CPU + 核显 WebGL/WebGPU 极其丝滑",
        "value": "把“高维数据空间探索”直接反哺日常工作（知识库整理、用户/科研数据聚类洞察）！",
    },

    # --- 方案 E：GitHub 前沿空间科技开源情报自动巡检与更新闭环 ---
    {
        "id": "方案 E", "name": "GitHub 空间科技开源情报自动巡检与月度刷新闭环", "stage": "1. 全量实测核验",
        "repos": "本目录 scripts/fetch_github.py (经 gh auth token 5000次/h)",
        "task": "每隔 1~3 个月双击 `一键刷新.bat`，强制刷新全部 115 核心库 + 16 Awesome 库的最新 Stars/Forks/真实 Watchers/最近更新日期并缓存原始 JSON。",
        "cmd": "uv run --python 3.12 --with requests python fetch_github.py --mode curated --refresh",
        "output": "最新全量核验的 data/cache/repos/*.json 与时间戳 fetch_meta.json",
        "hardware": "纯轻量网络脚本，约 1~2 分钟跑完",
        "value": "保证个人工具宝典永不过期、自动标出哪些老库跌出半年活跃。",
    },
    {
        "id": "方案 E", "name": "GitHub 空间科技开源情报自动巡检与月度刷新闭环", "stage": "2. 25 公式 + Awesome 递归挖新",
        "repos": "本目录 scripts/discover.py",
        "task": "自动执行 25 条高级搜索公式并递归解析 7 大 Awesome 清单 README，去重排除已收录仓库，筛出最新爆发的高星垂直新库。",
        "cmd": "uv run --python 3.12 --with requests python discover.py --verify-top 260",
        "output": "更新后的 data/candidates.json 与 Excel Sheet `06_待人工评审新库`",
        "hardware": "纯轻量脚本，约 2~3 分钟跑完",
        "value": "躺着持续捕获全球新诞生的 4D/空间/GeoAI 黑马仓库，且不污染精选主表。",
    },
    {
        "id": "方案 E", "name": "GitHub 空间科技开源情报自动巡检与月度刷新闭环", "stage": "3. 自动重建与零误差自检",
        "repos": "本目录 scripts/build_excel.py + scripts/verify_excel.py",
        "task": "自动重建 7-Sheet 深空科技风 Excel 宝典（公式/图表/DataBar 自动更新），并跑完缓存逐值比对 + 随机 5 库现场抽查验证零错误。",
        "cmd": "双击根目录 `一键刷新.bat` 全自动串联 4 步完成！",
        "output": "焕然一新的《全周期宝库全景图.xlsx》与自检 PASS 报告",
        "hardware": "纯 CPU，5 秒内完成 Excel 生成与校验",
        "value": "把一次性调研彻底转化为可复利演进的终身开源知识资产。",
    },
]

# ==============================================================================
# Sheet 01: 面向 4 类目标的推荐上手组合路线
# ==============================================================================
EXPLORATION_ROUTES: list[dict[str, str]] = [
    {
        "name": "路线 1：零门槛视觉沉浸漫游\n（先看懂、先震撼，建立宇宙与多维直觉）",
        "audience": "多维空间与宇宙视觉探索者 / 第 1 周零代码体验",
        "repos": "本目录 04_维度交互演示/index.html + zenorogue/hyperrogue + Stellarium/stellarium + CelestiaProject/Celestia + oseiskar/black-hole + hyqzz/Solar-Wanderer",
        "steps": "①双击离线 HTML 玩透 4D 6平面旋转/截面/双曲圆盘 → ②装 HyperRogue 走 15 分钟双曲空间 → ③打开黑洞 WebGL 页面感受引力透镜 → ④装 Stellarium+Celestia 从地球飞出银河系。",
        "output": "1 周内建立起 0D→4D、非欧曲率、黑洞弯曲时空与宏观宇宙尺度的完整立体体感；全程 2G 核显流畅无压力。",
    },
    {
        "name": "路线 2：多维空间硬核认知与动画创作\n（把公式变成 3Blue1Brown 级作品）",
        "audience": "想深度掌握 4D/非欧/相对论并产出可视化作品",
        "repos": "ManimCommunity/manim + enkimute/ganja.js + einsteinpy/einsteinpy + rantonels/starless + napari/napari + buddhi1980/mandelbulber2",
        "steps": "①用 Manim 写 30 行脚本渲染 4D 超立方体旋转动画 → ②用 ganja.js 浏览器玩转 4D 几何代数 → ③用 EinsteinPy 算旋转黑洞轨道并用 Starless CPU 光追出高清黑洞图 → ④把 4D 密度场丢进 Napari 拖 W 切片。",
        "output": "产出自己的 4D 科普短片、黑洞高清海报与 4D 切片实验室，全程纯 CPU+核显极度友好。",
    },
    {
        "name": "路线 3：真实天文与地球数字孪生科研实战\n（直连 NASA/ESA/微软云端免费真实数据）",
        "audience": "想用真实卫星/望远镜数据动手分析与做 3D 数字孪生",
        "repos": "stac-utils/pystac-client + planetary-computer-sdk-for-python + opengeos/leafmap + CesiumGS/cesium + lightkurve/lightkurve + astropy/astroquery",
        "steps": "①用 pystac-client+Planetary Computer 免账号拉取家乡最新哨兵卫星图与 DEM → ②用 Leafmap 生成前后对比交互网页 → ③用 Lightkurve 复现 NASA TESS 真实系外行星凌星发现 → ④用 Astroquery 拉 Gaia 真实恒星建 3D 银河。",
        "output": "跑通真实卫星遥感与深空观测数据管道，产出可分享的交互地图网页与科学分析报告；零大硬盘需求。",
    },
    {
        "name": "路线 4：高维数据反哺工作效率 + 自动情报巡检\n（把多维探索转化为日常生产力）",
        "audience": "希望将高维空间工具用于个人知识库、AI 向量洞察与长期开源追踪",
        "repos": "lmcinnes/umap + apple/embedding-atlas + scikit-tda/ripser.py + rerun-io/rerun + 本目录一键刷新.bat",
        "steps": "①把自己的笔记/文档/业务高维向量用 UMAP+PaCMAP 降维 → ②一条命令用 Apple Embedding Atlas 打开交互式知识宇宙星图发现聚类盲区 → ③用 Ripser 探测高维拓扑洞 → ④每季度双击 `一键刷新.bat` 巡检全球新晋黑马开源库。",
        "output": "把“高维空间”直接转化为个人知识图谱洞察力、高质量汇报可视化与自动更新的开源资产库。",
    },
]
