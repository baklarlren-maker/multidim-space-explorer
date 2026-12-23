#!/usr/bin/env python3
"""
GitHub 全景开源宝库深度发现引擎（种子池 + 25 条进阶 Search 公式 + Awesome README 递归提取）
产出：data/candidates.json（≥200 候选，含每个候选来源与真实核验元数据）
"""

from __future__ import annotations

import argparse
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fetch_github import (
    API_BASE,
    DATA_DIR,
    build_session,
    fetch_readme_snippet,
    fetch_repo,
    get_github_token,
    log_msg,
    write_fetch_meta,
)

CANDIDATES_PATH = DATA_DIR / "candidates.json"

# 1. 七大方向初始种子池（方向 4 多维空间深度加权；全部将经 API 实时核验，绝不盲信）
SEED_REPOS: dict[str, list[str]] = {
    "1. 宇宙与天文观测/天体物理": [
        "astropy/astropy",
        "astropy/astroquery",
        "astropy/photutils",
        "sunpy/sunpy",
        "adrn/gala",
        "hannorein/rebound",
        "gwpy/gwpy",
        "lightkurve/lightkurve",
        "exoplanet-dev/exoplanet",
        "yt-project/yt",
        "Stellarium/stellarium",
        "lsst/lsst",
        "esheldon/fitsio",
        "dfm/emcee",
        "healpy/healpy",
        "astropy/ccdproc",
        "astropy/specutils",
        "kbarbary/sep",
        "lscsoft/bilby",
        "jobovy/galpy",
        "gadget4/gadget4",
        "simonsfoundation/camb",
        "cmbant/CAMB",
        "lesgourg/class_public",
        "WorldWideTelescope/wwt-webgl-engine",
    ],
    "2. 太阳系、航天与深空轨道仿真": [
        "skyfielders/python-skyfield",
        "brandon-rhodes/python-sgp4",
        "hapsira/hapsira",
        "poliastro/poliastro",
        "CS-SI/Orekit",
        "AVSLab/basilisk",
        "nyx-space/nyx",
        "OpenSpace/OpenSpace",
        "CelestiaProject/Celestia",
        "nasa/cFS",
        "nasa/fprime",
        "nasa/openmct",
        "nasa/WorldWindJava",
        "shashwatak/satellite-js",
        "typpo/spacekit",
        "chrislgarry/Apollo-11",
        "satnogs/satnogs-client",
        "pytroll/pyorbital",
        "esa/pykep",
        "esa/pagmo2",
        "RocketPy-Team/RocketPy",
        "JSBSim-Team/jsbsim",
    ],
    "3. 地球数字孪生、GIS 与遥感对地观测": [
        "CesiumGS/cesium",
        "CesiumGS/3d-tiles",
        "visgl/deck.gl",
        "keplergl/kepler.gl",
        "maplibre/maplibre-gl-js",
        "rasterio/rasterio",
        "pydata/xarray",
        "gee-community/geemap",
        "opengeos/leafmap",
        "stac-utils/pystac",
        "stac-utils/pystac-client",
        "opendatacube/datacube-core",
        "iTowns/itowns",
        "qgis/QGIS",
        "OSGeo/gdal",
        "geopandas/geopandas",
        "shapely/shapely",
        "pyproj4/pyproj",
        "opengeos/geoai",
        "SciTools/cartopy",
        "Unidata/MetPy",
        "CliMA/Oceananigans.jl",
        "CliMA/ClimaAtmos.jl",
        "google/earthengine-api",
        "terriajs/terriajs",
        "AnalyticalGraphicsInc/cesium",
    ],
    "4. 多维空间、高维几何与非欧/时空探索": [
        # 4.1 数学动画与几何可视化引擎
        "ManimCommunity/manim",
        "3b1b/manim",
        "3b1b/videos",
        "motion-canvas/motion-canvas",
        "enkimute/ganja.js",
        "pygae/clifford",
        "jupyrdf/pygalgebra",
        # 4.2 4D / N 维几何与交互引擎
        "HackerPoet/Engine4D",
        "HackerPoet/MarbleMarcher",
        "HackerPoet/NonEuclidean",
        "HackerPoet/HyperEngine",
        "HackerPoet/FractalSoundExplorer",
        "Mashpoe/4D-Golf",
        "haxiomic/4d-toys",
        "dbarrett/tesseract",
        "miegakure/miegakure",
        "Jellevermandere/4D-Raymarching",
        "fogleman/ln",
        "d3/d3-geo",
        "scipy/scipy",
        # 4.3 双曲/球面非欧空间渲染
        "zenorogue/hyperrogue",
        "Roice3/HyperbolicTilings",
        "HenrySeg/non-euclidean_VR",
        "t-k-/curved-spaces",
        "mtrebi/hyperbolic-space",
        "jeffrey-weeks/curved-spaces",
        "mtwomey/hyperbolic",
        "vanderlin/Hyperbolic",
        # 4.4 广义相对论/黑洞/虫洞光线追踪与时空弯曲
        "einsteinpy/einsteinpy",
        "rantonels/starless",
        "oseiskar/black-hole",
        "ebruneton/black_hole_shader",
        "kavan010/black_hole",
        "BlackHole-Raytracer/BlackHole",
        "rossning92/Blackhole",
        "c-c-t/geodesic",
        "sxs-collaboration/scri",
        "black-hole-perturbation-toolkit/BHPToolkit",
        "eht-imaging/eht-imaging",
        "achael/eht-imaging",
        # 4.5 拓扑、流形、微分几何与 TDA
        "geomstats/geomstats",
        "GUDHI/gudhi-devel",
        "scikit-tda/ripser.py",
        "scikit-tda/persim",
        "giotto-ai/giotto-tda",
        "nmwsharp/polyscope",
        "nmwsharp/geometry-central",
        "libigl/libigl",
        "SymPy/sympy",
        "sagemath/sage",
        # 4.6 分形几何与分形维探索
        "buddhi1980/mandelbulber2",
        "jblang/xaoS",
        "xaos-project/XaoS",
        "bernhard-marx/Mandelbrot",
        "kbinani/glsl-viewer",
        # 4.7 高维数据流形降维与高维空间投影可视化
        "lmcinnes/umap",
        "pavlin-policar/openTSNE",
        "KrishnaswamyLab/PHATE",
        "YingfanWang/PaCMAP",
        "facebookresearch/faiss",
        "qdrant/qdrant",
        "embeddings-viz/embedding-atlas",
        "apple/embedding-atlas",
        "nomic-ai/nomic",
        "PAIR-code/facets",
    ],
    "5. 沉浸式空间渲染、WebGL/3D/VR 与科学可视化引擎": [
        "mrdoob/three.js",
        "BabylonJS/Babylon.js",
        "pyvista/pyvista",
        "Kitware/VTK",
        "Kitware/ParaView",
        "potree/potree",
        "vispy/vispy",
        "napari/napari",
        "taichi-dev/taichi",
        "Genesis-Embodied-AI/Genesis",
        "godotengine/godot",
        "bevyengine/bevy",
        "isl-org/Open3D",
        "blender/blender",
        "rerun-io/rerun",
        "nerfstudio-project/nerfstudio",
        "graphdeco-inria/gaussian-splatting",
        "playcanvas/supersplat",
        "pmndrs/react-three-fiber",
        "pmndrs/drei",
    ],
    "6. AI + 天文 / 地球 / 空间科学（AI4Space & GeoAI）": [
        "microsoft/torchgeo",
        "opengeos/segment-geospatial",
        "google-deepmind/graphcast",
        "NVIDIA/earth2studio",
        "NVIDIA/physicsnemo",
        "NASA-IMPACT/Prithvi-EO-2.0",
        "NASA-IMPACT/Prithvi-WxC",
        "PolymathicAI/AstroCLIP",
        "PolymathicAI/the_well",
        "azavea/raster-vision",
        "microsoft/aurora",
        "ecmwf/anemoi-core",
        "IBM/terratorch",
        "allenai/satlas",
        "satellite-image-deep-learning/techniques",
        "deepmind/graphcast",
        "huggingface/transformers",
    ],
    "7. 开放科学数据源、API 封装与 Awesome 导航总库": [
        "seap-udea/awesome-astronomy",
        "orbitalindex/awesome-space",
        "sshuair/awesome-gis",
        "acgeospatial/awesome-earthobservation-code",
        "satellite-image-deep-learning/awesome-satellite-imagery-datasets",
        "chrieke/awesome-satellite-imagery-datasets",
        "rossant/awesome-math",
        "mikolalysenko/awesome-geometry",
        "microsoft/planetary-computer-sdk-for-python",
        "radiantearth/stac-spec",
        "nasa/API-Docs",
        "NASA-Planetary-Science/planetarypy",
        "sentinel-hub/sentinelhub-py",
        "opengeos/awesome-gee-community-catalog",
        "giswqs/Awesome-GEE",
        "bellingcat/awesome-open-geoscience",
        "softwareunderground/awesome-open-geoscience",
        "esa-esdc/xcube",
        "earthaccess/earthaccess",
        "nsidc/earthaccess",
    ],
}

# 2. 25 条进阶 GitHub Search API 挖掘公式（与 Sheet 04 实操公式库保持同步）
SEARCH_QUERIES: list[dict[str, str]] = [
    # 方向 4 重点多维空间（10 条）
    {"dir": "4. 多维空间、高维几何与非欧/时空探索", "q": "4d raymarching OR 4d engine OR tesseract OR hypercube stars:>150 archived:false"},
    {"dir": "4. 多维空间、高维几何与非欧/时空探索", "q": "topic:4d stars:>80 archived:false"},
    {"dir": "4. 多维空间、高维几何与非欧/时空探索", "q": "non-euclidean OR hyperbolic geometry rendering OR raymarching stars:>150 archived:false"},
    {"dir": "4. 多维空间、高维几何与非欧/时空探索", "q": "topic:non-euclidean stars:>50 archived:false"},
    {"dir": "4. 多维空间、高维几何与非欧/时空探索", "q": "black hole raytracer OR general relativity geodesic visualization stars:>150 archived:false"},
    {"dir": "4. 多维空间、高维几何与非欧/时空探索", "q": "topic:general-relativity stars:>100 archived:false"},
    {"dir": "4. 多维空间、高维几何与非欧/时空探索", "q": "topological data analysis OR persistent homology OR riemannian manifold stars:>200 archived:false"},
    {"dir": "4. 多维空间、高维几何与非欧/时空探索", "q": "topic:fractal stars:>500 archived:false"},
    {"dir": "4. 多维空间、高维几何与非欧/时空探索", "q": "geometric algebra OR clifford algebra visualization stars:>150 archived:false"},
    {"dir": "4. 多维空间、高维几何与非欧/时空探索", "q": "dimensionality reduction visualization manifold UMAP OR t-SNE stars:>1000 archived:false"},
    # 方向 1 天文（3 条）
    {"dir": "1. 宇宙与天文观测/天体物理", "q": "topic:astronomy stars:>400 pushed:>=2025-01-01 archived:false"},
    {"dir": "1. 宇宙与天文观测/天体物理", "q": "n-body simulation OR gravitational waves OR exoplanet python stars:>200 archived:false"},
    {"dir": "1. 宇宙与天文观测/天体物理", "q": "planetarium OR star catalog OR sky map 3d stars:>300 archived:false"},
    # 方向 2 航天轨道（3 条）
    {"dir": "2. 太阳系、航天与深空轨道仿真", "q": "topic:orbital-mechanics stars:>100 archived:false"},
    {"dir": "2. 太阳系、航天与深空轨道仿真", "q": "satellite tracking sgp4 OR tle visualization 3d stars:>200 archived:false"},
    {"dir": "2. 太阳系、航天与深空轨道仿真", "q": "solar system 3d simulation OR universe explorer webgl stars:>300 archived:false"},
    # 方向 3 地球数字孪生/GIS/遥感（3 条）
    {"dir": "3. 地球数字孪生、GIS 与遥感对地观测", "q": "topic:3d-tiles stars:>150 pushed:>=2025-01-01 archived:false"},
    {"dir": "3. 地球数字孪生、GIS 与遥感对地观测", "q": "topic:remote-sensing python stars:>400 pushed:>=2025-01-01 archived:false"},
    {"dir": "3. 地球数字孪生、GIS 与遥感对地观测", "q": "climate model OR ocean simulation OR global terrain visualization stars:>300 archived:false"},
    # 方向 5 沉浸式渲染/科视（2 条）
    {"dir": "5. 沉浸式空间渲染、WebGL/3D/VR 与科学可视化引擎", "q": "topic:scientific-visualization stars:>500 pushed:>=2025-01-01 archived:false"},
    {"dir": "5. 沉浸式空间渲染、WebGL/3D/VR 与科学可视化引擎", "q": "procedural planet OR procedural universe rendering webgl OR rust stars:>300 archived:false"},
    # 方向 6 AI4Space / GeoAI（2 条）
    {"dir": "6. AI + 天文 / 地球 / 空间科学（AI4Space & GeoAI）", "q": "earth observation foundation model OR weather forecasting ai OR geospatial deep learning stars:>300 pushed:>=2025-01-01 archived:false"},
    {"dir": "6. AI + 天文 / 地球 / 空间科学（AI4Space & GeoAI）", "q": "astronomy machine learning OR astrophysics foundation model stars:>150 archived:false"},
    # 方向 7 Awesome & Open Data（2 条）
    {"dir": "7. 开放科学数据源、API 封装与 Awesome 导航总库", "q": "awesome space OR awesome astronomy OR awesome gis OR awesome remote sensing in:name stars:>300 archived:false"},
    {"dir": "7. 开放科学数据源、API 封装与 Awesome 导航总库", "q": "topic:stac stars:>120 archived:false"},
]

# 3. 递归挖掘的重点 Awesome 清单
AWESOME_RECURSION_TARGETS: list[tuple[str, str]] = [
    ("orbitalindex/awesome-space", "2. 太阳系、航天与深空轨道仿真"),
    ("seap-udea/awesome-astronomy", "1. 宇宙与天文观测/天体物理"),
    ("sshuair/awesome-gis", "3. 地球数字孪生、GIS 与遥感对地观测"),
    ("acgeospatial/awesome-earthobservation-code", "3. 地球数字孪生、GIS 与遥感对地观测"),
    ("mikolalysenko/awesome-geometry", "4. 多维空间、高维几何与非欧/时空探索"),
    ("rossant/awesome-math", "4. 多维空间、高维几何与非欧/时空探索"),
    ("softwareunderground/awesome-open-geoscience", "7. 开放科学数据源、API 封装与 Awesome 导航总库"),
]

GH_LINK_RE = re.compile(r"https?://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)")
IGNORE_OWNERS = {"topics", "orgs", "users", "marketplace", "sponsors", "features", "about", "pricing", "login", "signup", "explore", "settings", "collections", "events"}


def run_search_query(sess, q: str, per_page: int = 12) -> list[dict[str, Any]]:
    url = f"{API_BASE}/search/repositories"
    params = {"q": q, "sort": "stars", "order": "desc", "per_page": per_page}
    try:
        resp = sess.get(url, params=params, timeout=20)
        if resp.status_code == 200:
            return resp.json().get("items", [])
        if resp.status_code in (403, 429):
            log_msg(f"Search API 限流({resp.status_code})，休眠 15s 重试: {q[:45]}")
            time.sleep(15)
            resp = sess.get(url, params=params, timeout=20)
            if resp.status_code == 200:
                return resp.json().get("items", [])
        log_msg(f"Search API 返回 {resp.status_code}: {q[:60]}")
    except Exception as exc:
        log_msg(f"Search API 异常: {exc}")
    return []


def extract_github_repos_from_markdown(md_text: str, max_repos: int = 40) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for owner, repo in GH_LINK_RE.findall(md_text):
        ol = owner.lower()
        rl = repo.rstrip(".,;:)]}").replace(".git", "")
        if ol in IGNORE_OWNERS or not rl or rl.lower() in ("issues", "pulls", "releases", "wiki", "blob", "tree"):
            continue
        key = f"{ol}/{rl.lower()}"
        if key not in seen:
            seen.add(key)
            found.append(f"{owner}/{rl}")
            if len(found) >= max_repos:
                break
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description="深度挖掘 GitHub 多维空间与宇宙地球开源候选库")
    parser.add_argument("--verify-top", type=int, default=260, help="对候选池前 N 个执行单仓库 API 核验")
    parser.add_argument("--refresh", action="store_true", help="强制刷新缓存")
    args = parser.parse_args()

    token, source = get_github_token()
    authenticated = bool(token)
    sess = build_session(token)
    log_msg(f"启动 discover.py | auth={source}")

    # 候选字典：key = lower full_name
    pool: dict[str, dict[str, Any]] = {}

    def add_candidate(repo: str, direction: str, origin: str, search_stars: int | None = None, desc: str = "") -> None:
        clean = repo.strip().strip("/")
        if "/" not in clean:
            return
        k = clean.lower()
        if k not in pool:
            pool[k] = {
                "repo": clean,
                "suggested_direction": direction,
                "origins": [origin],
                "search_stars_hint": search_stars or 0,
                "search_desc_hint": desc or "",
            }
        else:
            if origin not in pool[k]["origins"]:
                pool[k]["origins"].append(origin)
            if search_stars and search_stars > pool[k]["search_stars_hint"]:
                pool[k]["search_stars_hint"] = search_stars

    # 步骤 1：导入种子池
    for direction, repos in SEED_REPOS.items():
        for r in repos:
            add_candidate(r, direction, "seed", search_stars=999999)
    log_msg(f"种子导入完成: {len(pool)} 个")

    # 步骤 2：执行 25 条进阶 Search 公式
    for idx, sq in enumerate(SEARCH_QUERIES, 1):
        items = run_search_query(sess, sq["q"], per_page=10)
        for it in items:
            add_candidate(
                it["full_name"],
                sq["dir"],
                f"search#{idx}",
                search_stars=int(it.get("stargazers_count", 0)),
                desc=it.get("description") or "",
            )
        time.sleep(2.2 if authenticated else 7.0)
    log_msg(f"25 条 Search 公式挖掘完成，候选池规模: {len(pool)} 个")

    # 步骤 3：Awesome 清单 README 递归提取
    awesome_added = 0
    for awesome_repo, direction in AWESOME_RECURSION_TARGETS:
        md = fetch_readme_snippet(sess, awesome_repo, max_chars=80000, force=args.refresh)
        if not md:
            continue
        links = extract_github_repos_from_markdown(md, max_repos=25)
        for r in links:
            if r.lower() == awesome_repo.lower():
                continue
            before = len(pool)
            add_candidate(r, direction, f"awesome:{awesome_repo}", search_stars=500)
            if len(pool) > before:
                awesome_added += 1
    log_msg(f"Awesome 递归新增 {awesome_added} 个候选，当前候选池总计: {len(pool)} 个")

    # 步骤 4：按优先级排序并对 Top N 进行单仓库精确 API 核验（获取真实 subscribers_count）
    ordered = sorted(
        pool.values(),
        key=lambda x: (
            1 if "seed" in x["origins"] else 0,
            len(x["origins"]),
            x["search_stars_hint"],
        ),
        reverse=True,
    )

    to_verify = ordered[: args.verify_top]
    log_msg(f"开始单仓库精确 API 核验 Top {len(to_verify)} 个候选...")

    verified_list: list[dict[str, Any]] = []
    seen_real_names: set[str] = set()

    for idx, cand in enumerate(to_verify, 1):
        rec = fetch_repo(
            sess,
            cand["repo"],
            authenticated=authenticated,
            max_age_hours=24.0,
            force=args.refresh,
        )
        if rec.get("_ok"):
            real_key = rec["full_name"].lower()
            if real_key in seen_real_names:
                continue
            seen_real_names.add(real_key)
            merged = {
                "repo": rec["full_name"],
                "requested_name": cand["repo"],
                "suggested_direction": cand["suggested_direction"],
                "origins": cand["origins"],
                "ok": True,
                "stars": rec["stargazers_count"],
                "forks": rec["forks_count"],
                "watchers": rec["subscribers_count"],
                "pushed_at": rec["pushed_at"][:10] if rec["pushed_at"] else "",
                "archived": rec["archived"],
                "language": rec["language"],
                "license": rec["license"],
                "description": rec["description"],
                "topics": rec["topics"],
                "html_url": rec["html_url"],
                "homepage": rec["homepage"],
            }
            verified_list.append(merged)
        else:
            verified_list.append(
                {
                    "repo": cand["repo"],
                    "suggested_direction": cand["suggested_direction"],
                    "origins": cand["origins"],
                    "ok": False,
                    "error": rec.get("_error", "unknown"),
                }
            )
        if idx % 40 == 0:
            log_msg(f"  精确核验进度: {idx}/{len(to_verify)}")
        if not authenticated:
            time.sleep(61)

    # 按 stars 降序排列保存
    verified_list.sort(key=lambda x: x.get("stars", -1), reverse=True)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    out = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_discovered_pool": len(pool),
        "total_verified": len(verified_list),
        "ok_verified": sum(1 for x in verified_list if x.get("ok")),
        "candidates": verified_list,
    }
    CANDIDATES_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    write_fetch_meta(sess, source, extra={"discover_pool": len(pool), "discover_verified": len(verified_list)})
    log_msg(
        f"discover.py 完成！总发现池 {len(pool)}，已精确核验 {out['ok_verified']}/{len(verified_list)}，结果写入 {CANDIDATES_PATH}"
    )


if __name__ == "__main__":
    main()
