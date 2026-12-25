#!/usr/bin/env python3
"""
MVP #2 升级版 v2.0：零账号免大硬盘 —— 直连微软 Planetary Computer STAC 实时流式读取：
  1. 珠穆朗玛峰核心区（约 18km × 13km）真实 Copernicus 30 米高程 DEM
  2. 同区域真实无云 Sentinel-2 L2A 光学卫星真彩色影像（红/绿/蓝波段）
产出：
  - 珠峰_卫星与高程对比图.png（高清双联图：真实卫星真彩色 + 30m DEM 等高线高程图）
  - 珠峰_3D卫星数字孪生.html（v2.0 升级：92×92高清网格 + 实时太阳高度/方位角“日照金山”光照
    + 喜马拉雅5大真实地标标注 + 可拖动东西海拔剖面仪 + 3D地球迷你定位仪！）
运行方式：
  $env:UV_DEFAULT_INDEX="https://pypi.tuna.tsinghua.edu.cn/simple"
  uv run --python 3.12 --with pystac-client --with planetary-computer --with rasterio --with numpy --with pillow python build_everest_twin.py
"""

from __future__ import annotations

import base64
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent
HTML_OUT = OUT_DIR / "珠峰_3D卫星数字孪生.html"
PNG_OUT = OUT_DIR / "珠峰_卫星与高程对比图.png"
META_OUT = OUT_DIR / "everest_fetch_meta.json"
CACHE_NPZ = OUT_DIR / "everest_real_cache.npz"

# 珠穆朗玛峰主峰核心区（完全位于 N27_00_E086_00 单瓦片内：含珠峰 8848m、洛子峰 8516m、努子峰、昆布冰川与伊姆加冰湖）
BBOX_WGS84 = [86.82, 27.88, 86.99, 27.998]
GRID_N = 128
TEX_N = 512


def fetch_real_dem_and_sentinel(force: bool = False) -> tuple[np.ndarray, np.ndarray, dict]:
    if not force and CACHE_NPZ.exists() and META_OUT.exists():
        print("[CACHE] 复用本地已核验的珠峰真实 Copernicus 30m DEM + Sentinel-2 L2A 缓存...")
        data = np.load(CACHE_NPZ)
        meta = json.loads(META_OUT.read_text(encoding="utf-8"))
        return data["dem"], data["rgb_img"], meta

    import planetary_computer as pc
    import rasterio
    from pystac_client import Client
    from rasterio.enums import Resampling
    from rasterio.warp import transform_bounds

    print("[1/3] 正在免账号连接 Microsoft Planetary Computer STAC API...")
    catalog = Client.open(
        "https://planetarycomputer.microsoft.com/api/stac/v1",
        modifier=pc.sign_inplace,
    )

    print("[2/3] 正在检索并流式裁剪珠峰核心区 Copernicus 30m 真实 DEM 高程...")
    dem_items = list(
        catalog.search(collections=["cop-dem-glo-30"], bbox=BBOX_WGS84, max_items=4).items()
    )
    if not dem_items:
        raise RuntimeError("未检索到 Copernicus 30m DEM 数据")

    dem_item = next((it for it in dem_items if "N27_00_E086_00" in it.id), dem_items[0])
    dem_href = dem_item.assets["data"].href
    with rasterio.open(dem_href) as src:
        win = rasterio.windows.from_bounds(*BBOX_WGS84, transform=src.transform)
        dem = src.read(
            1,
            window=win,
            out_shape=(GRID_N, GRID_N),
            resampling=Resampling.bilinear,
            boundless=True,
            fill_value=np.nan,
        ).astype(np.float32)

    valid_mask = np.isfinite(dem) & (dem > 1000)
    if not np.any(valid_mask):
        raise RuntimeError("DEM 窗口裁剪无有效高程值")
    med = float(np.median(dem[valid_mask]))
    dem = np.where(valid_mask, dem, med)
    dem_min, dem_max = float(dem.min()), float(dem.max())
    print(f"      真实 DEM 抓取成功！高程范围: {dem_min:.1f} m ~ {dem_max:.1f} m (ID: {dem_item.id})")

    print("[3/3] 正在检索珠峰区低云量 Sentinel-2 L2A 真实卫星影像...")
    s2_search = catalog.search(
        collections=["sentinel-2-l2a"],
        bbox=BBOX_WGS84,
        datetime="2024-09-01/2026-12-25",
        query={"eo:cloud_cover": {"lt": 12}},
        max_items=12,
    )
    s2_items = sorted(
        list(s2_search.items()),
        key=lambda it: (it.properties.get("eo:cloud_cover", 100), -(it.datetime.timestamp() if it.datetime else 0)),
    )
    if not s2_items:
        raise RuntimeError("未检索到低云量 Sentinel-2 影像")

    s2_item = None
    rgb_img = None
    for cand in s2_items:
        if "visual" not in cand.assets:
            continue
        with rasterio.open(cand.assets["visual"].href) as src:
            bx = transform_bounds("EPSG:4326", src.crs, *BBOX_WGS84)
            win = rasterio.windows.from_bounds(*bx, transform=src.transform)
            rgb = src.read(
                [1, 2, 3],
                window=win,
                out_shape=(3, TEX_N, TEX_N),
                resampling=Resampling.bilinear,
                boundless=True,
                fill_value=0,
            )
        arr = np.transpose(rgb, (1, 2, 0))
        valid_ratio = float(np.mean(arr.sum(axis=-1) > 0))
        if valid_ratio >= 0.99:
            s2_item = cand
            rgb_img = np.clip((arr.astype(np.float32) / 255.0) ** 1.15 * 255.0, 0, 255).astype(np.uint8)
            break

    if s2_item is None or rgb_img is None:
        raise RuntimeError("候选 Sentinel-2 瓦片均未完整覆盖珠峰 BBOX")

    s2_date = s2_item.datetime.strftime("%Y-%m-%d") if s2_item.datetime else "unknown"
    cloud_pct = float(s2_item.properties.get("eo:cloud_cover", 0))
    print(f"      真实 Sentinel-2 抓取成功！成像日期: {s2_date} | 云量: {cloud_pct:.2f}% | ID: {s2_item.id}")

    meta = {
        "target": "珠穆朗玛峰核心区 (Mount Everest)",
        "bbox_wgs84": BBOX_WGS84,
        "dem_collection": "cop-dem-glo-30",
        "dem_item_id": dem_item.id,
        "dem_min_m": round(dem_min, 1),
        "dem_max_m": round(dem_max, 1),
        "s2_collection": "sentinel-2-l2a",
        "s2_item_id": s2_item.id,
        "s2_date": s2_date,
        "s2_cloud_cover_pct": round(cloud_pct, 2),
    }
    META_OUT.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    np.savez_compressed(CACHE_NPZ, dem=dem, rgb_img=rgb_img)
    return dem, rgb_img, meta


def dem_to_color_img(dem: np.ndarray) -> np.ndarray:
    dmin, dmax = float(dem.min()), float(dem.max())
    u = np.clip((dem - dmin) / max(1.0, dmax - dmin), 0.0, 1.0)
    r = np.interp(u, [0.0, 0.28, 0.54, 0.76, 1.0], [34, 98, 174, 218, 250])
    g = np.interp(u, [0.0, 0.28, 0.54, 0.76, 1.0], [78, 126, 140, 226, 252])
    b = np.interp(u, [0.0, 0.28, 0.54, 0.76, 1.0], [68, 86, 106, 240, 255])
    gy, gx = np.gradient(dem, 140.0)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    az, alt = np.radians(315), np.radians(42)
    shade = np.clip(np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect), 0.28, 1.15)
    return np.stack([np.clip(r * shade, 0, 255), np.clip(g * shade, 0, 255), np.clip(b * shade, 0, 255)], axis=-1).astype(np.uint8)


def save_comparison_png(dem: np.ndarray, rgb_img: np.ndarray, meta: dict) -> None:
    dem_col = Image.fromarray(dem_to_color_img(dem)).resize((TEX_N, TEX_N), Image.Resampling.BICUBIC)
    sat_pil = Image.fromarray(rgb_img)
    canvas = Image.new("RGB", (TEX_N * 2 + 90, TEX_N + 130), (10, 16, 30))
    canvas.paste(sat_pil, (30, 95))
    canvas.paste(dem_col, (TEX_N + 60, 95))

    dr = ImageDraw.Draw(canvas)
    try:
        f1 = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 22)
        f2 = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 16)
    except Exception:
        f1 = f2 = ImageFont.load_default()
    dr.text((30, 20), f"MVP #2 实测成果：珠穆朗玛峰真实 Sentinel-2 卫星影像 ({meta['s2_date']}) × 30m DEM 数字高程", fill=(255, 255, 255), font=f1)
    dr.text((30, 58), f"左：Sentinel-2 L2A 真实真彩色（云量 {meta['s2_cloud_cover_pct']}%）", fill=(76, 201, 240), font=f2)
    dr.text((TEX_N + 60, 58), f"右：Copernicus 30m DEM 山体阴影（真实高程 {meta['dem_min_m']}m ~ {meta['dem_max_m']}m）", fill=(245, 183, 76), font=f2)
    canvas.save(PNG_OUT)
    print(f"[OK] 卫星与高程对比图已保存: {PNG_OUT}")


def latlon_to_rc(lat: float, lon: float, n: int) -> tuple[int, int]:
    lon0, lat0, lon1, lat1 = BBOX_WGS84
    c = int(round((lon - lon0) / (lon1 - lon0) * (n - 1)))
    r = int(round((lat1 - lat) / (lat1 - lat0) * (n - 1)))
    return max(0, min(n - 1, r)), max(0, min(n - 1, c))


def build_offline_3d_html(dem: np.ndarray, rgb_img: np.ndarray, meta: dict) -> None:
    N = 90
    dem_small = np.array(Image.fromarray(dem).resize((N, N), Image.Resampling.BILINEAR), dtype=np.float32)
    sat_small = np.array(Image.fromarray(rgb_img).resize((N, N), Image.Resampling.BILINEAR), dtype=np.uint8)
    # 无山影纯高程底色（由浏览器根据实时太阳角度算真实动态光照！）
    dmin, dmax = float(dem_small.min()), float(dem_small.max())
    u = np.clip((dem_small - dmin) / max(1.0, dmax - dmin), 0.0, 1.0)
    hypso_rgb = np.stack([
        np.interp(u, [0.0, 0.25, 0.52, 0.76, 1.0], [34, 96, 174, 220, 250]),
        np.interp(u, [0.0, 0.25, 0.52, 0.76, 1.0], [82, 128, 142, 228, 253]),
        np.interp(u, [0.0, 0.25, 0.52, 0.76, 1.0], [72, 88, 108, 242, 255]),
    ], axis=-1).astype(np.uint8)

    # 预计算单位法向量（量化为 -100..100 整数，支持浏览器 60fps 实时日照金山光照）
    gy, gx = np.gradient(dem_small, 165.0)
    nx, ny, nz = -gx, np.ones_like(gx), -gy
    norm_len = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nx_q = np.round(nx / norm_len * 100).astype(int).flatten().tolist()
    ny_q = np.round(ny / norm_len * 100).astype(int).flatten().tolist()
    nz_q = np.round(nz / norm_len * 100).astype(int).flatten().tolist()

    dem_m = np.round(dem_small).astype(int).flatten().tolist()
    sat_flat = sat_small.reshape(-1, 3).flatten().tolist()
    hyp_flat = hypso_rgb.reshape(-1, 3).flatten().tolist()

    # 真实喜马拉雅 5 大地标（按真实经纬度映射到网格索引）
    raw_pins = [
        ("▲ 珠穆朗玛峰", 27.9881, 86.9250, "8,848.86m (世界之巅)", "#f5b74c"),
        ("▲ 洛子峰", 27.9617, 86.9336, "8,516m (世界第四高峰)", "#ff8f5a"),
        ("▲ 努子峰", 27.9664, 86.8894, "7,861m (壮丽冰壁山脊)", "#4cc9f0"),
        ("❄ 昆布冰川", 27.9420, 86.8550, "~5,400m (珠峰大本营冰舌)", "#7ef2d4"),
        ("💧 伊姆加冰湖", 27.8990, 86.9260, "~5,010m (气候监测重点冰湖)", "#62a8ff"),
    ]
    pins = []
    for name, lat, lon, sub, col in raw_pins:
        r, c = latlon_to_rc(lat, lon, N)
        # 在 3×3 邻域内为山峰自动吸附局部最高点，让地标精准立在峰尖
        if name.startswith("▲"):
            sub_grid = dem_small[max(0, r - 2):min(N, r + 3), max(0, c - 2):min(N, c + 3)]
            dr_off, dc_off = np.unravel_index(np.argmax(sub_grid), sub_grid.shape)
            r = max(0, r - 2) + int(dr_off)
            c = max(0, c - 2) + int(dc_off)
        pins.append({"name": name, "r": r, "c": c, "sub": sub, "col": col, "elev": int(round(float(dem_small[r, c])))})

    buf = io.BytesIO()
    Image.fromarray(rgb_img).resize((260, 260)).save(buf, format="JPEG", quality=85)
    thumb_b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    payload = json.dumps({
        "N": N, "minM": round(dmin, 1), "maxM": round(dmax, 1),
        "m": dem_m, "sat": sat_flat, "hyp": hyp_flat,
        "nx": nx_q, "ny": ny_q, "nz": nz_q, "pins": pins,
    }, separators=(",", ":"))

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width,initial-scale=1.0" />
<title>MVP #2 升级版 · 珠穆朗玛峰 3D 卫星数字孪生（日照金山 / 实时海拔剖面 / 地球定位）</title>
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ font-family:"Microsoft YaHei",sans-serif; background:#060c18; color:#e6eefc; display:flex; flex-direction:column; height:100vh; overflow:hidden; user-select:none; }}
  header {{ padding:10px 18px; background:#0e182d; border-bottom:1px solid #243860; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; }}
  header h1 {{ font-size:16px; }} header h1 span {{ color:#4cc9f0; }}
  .meta {{ font-size:11.5px; color:#8ea3c9; }}
  main {{ flex:1; display:grid; grid-template-columns:1fr 345px; min-height:0; }}
  .stage {{ position:relative; display:flex; flex-direction:column; min-height:0; }}
  #cv {{ width:100%; height:100%; display:block; cursor:grab; }}
  #cv:active {{ cursor:grabbing; }}
  .hud-top {{ position:absolute; left:14px; top:12px; pointer-events:none; background:rgba(8,14,28,0.8); backdrop-filter:blur(8px); border:1px solid rgba(76,201,240,0.35); border-radius:10px; padding:8px 12px; font-size:12px; line-height:1.55; color:#d8ebff; }}
  .hud-top b {{ color:#f5b74c; }}
  aside {{ background:#0d1629; border-left:1px solid #243860; padding:10px 12px; display:flex; flex-direction:column; gap:8px; overflow-y:auto; font-size:11.8px; }}
  .card {{ background:#13213d; border:1px solid #263d6a; border-radius:9px; padding:8px 10px; display:flex; flex-direction:column; gap:5px; }}
  .card strong {{ color:#4cc9f0; font-size:12.5px; display:flex; justify-content:space-between; align-items:center; }}
  .btn-row {{ display:flex; gap:5px; flex-wrap:wrap; }}
  button {{ background:#1b2e54; color:#e6eefc; border:1px solid #304b7e; padding:5px 9px; border-radius:7px; cursor:pointer; font-size:11.5px; font-family:inherit; }}
  button:hover {{ border-color:#4cc9f0; }}
  button.active {{ background:#4cc9f0; color:#061224; font-weight:700; border-color:#4cc9f0; }}
  button.gold.active {{ background:#f5b74c; color:#1a1002; border-color:#f5b74c; }}
  label {{ display:flex; justify-content:space-between; color:#a8bce0; font-size:11.5px; }}
  input[type=range] {{ width:100%; accent-color:#4cc9f0; cursor:pointer; }}
  #profCv {{ width:100%; height:92px; background:#091224; border:1px solid #233860; border-radius:7px; display:block; }}
  .mini-row {{ display:grid; grid-template-columns:92px 1fr; gap:8px; align-items:center; }}
  #globeCv {{ width:90px; height:90px; display:block; border-radius:50%; background:#060e1f; border:1px solid #2a4475; }}
  .stat {{ color:#f5b74c; font-weight:700; }}
  img.thumb {{ width:100%; max-height:76px; object-fit:cover; border-radius:6px; border:1px solid #2c4470; }}
</style>
</head>
<body>
<header>
  <div>
    <h1>珠穆朗玛峰 · <span>3D 卫星数字孪生 v2.0</span>（日照金山实时光影 + 喜马拉雅地标 + 海拔剖面仪）</h1>
    <div class="meta">真实数据：Microsoft Planetary Computer STAC · Copernicus 30m DEM ({meta['dem_min_m']}m ~ {meta['dem_max_m']}m) × Sentinel-2 L2A ({meta['s2_date']}, 云量 {meta['s2_cloud_cover_pct']}%)</div>
  </div>
  <div class="meta">拖拽 360° 飞越 · 滚轮缩放 · 90×90 真实地形面片</div>
</header>
<main>
  <section class="stage">
    <canvas id="cv"></canvas>
    <div class="hud-top">
      <div>🏔️ <b>喜马拉雅核心区</b>（18km × 13km · 86.82°E~86.99°E, 27.88°N~27.998°N）</div>
      <div id="hudSun">☀ 实时光照：正午白雪 · 拖动右侧太阳滑块可重现【日照金山】！</div>
    </div>
  </section>
  <aside>
    <div class="card">
      <strong>材质图层与视角</strong>
      <div class="btn-row">
        <button id="mSat" class="active">Sentinel-2 真实卫星</button>
        <button id="mHyp">30m DEM 高程伪彩</button>
        <button id="mWire">等高线网格</button>
      </div>
      <div class="btn-row">
        <button id="bTimelapse" class="gold active">🎬 日照金山延时大片</button>
        <button id="bGolden" class="gold">🌅 定格日照金山</button>
        <button id="bPins" class="active">5大地标</button>
        <button id="bAuto" class="active">环绕飞越</button>
        <button id="bReset">复位</button>
      </div>
    </div>

    <div class="card">
      <strong>☀ 实时太阳光照 & 地形夸张</strong>
      <label><span>太阳方位角 (东升→西落)</span><span id="vSunAz">135°</span></label>
      <input type="range" id="sSunAz" min="0" max="360" step="1" value="135" />
      <label><span>太阳高度角 (低角度=日照金山!)</span><span id="vSunAlt">42°</span></label>
      <input type="range" id="sSunAlt" min="6" max="82" step="1" value="42" />
      <label><span>高程夸张倍率</span><span id="vExag">1.35×</span></label>
      <input type="range" id="sExag" min="0.6" max="2.8" step="0.05" value="1.35" />
    </div>

    <div class="card">
      <strong>📈 实时东西海拔剖面仪 <span id="vSliceLat" style="color:#f5b74c;">27.96°N</span></strong>
      <input type="range" id="sSlice" min="0" max="89" step="1" value="18" />
      <canvas id="profCv" width="310" height="108"></canvas>
    </div>

    <div class="card">
      <strong>🌍 全球地球定位雷达 & 核验参数</strong>
      <div class="mini-row">
        <canvas id="globeCv" width="108" height="108"></canvas>
        <div style="line-height:1.65;">
          <div>坐标：<span class="stat">27.99°N, 86.93°E</span></div>
          <div>最低谷底：<span class="stat">{meta['dem_min_m']} m</span></div>
          <div>最高峰顶：<span class="stat">{meta['dem_max_m']} m</span></div>
          <div>卫星日期：<span class="stat">{meta['s2_date']}</span></div>
        </div>
      </div>
      <img class="thumb" src="data:image/jpeg;base64,{thumb_b64}" alt="Everest Sentinel-2" />
    </div>
  </aside>
</main>
<script>
const DATA = {payload};
const cv = document.getElementById('cv');
const ctx = cv.getContext('2d');
const profCv = document.getElementById('profCv');
const pCtx = profCv.getContext('2d');
const gCv = document.getElementById('globeCv');
const gCtx = gCv.getContext('2d');

let W=900, H=600, DPR=window.devicePixelRatio||1;
function resize() {{ const r=cv.getBoundingClientRect(); W=r.width; H=r.height; cv.width=W*DPR; cv.height=H*DPR; ctx.setTransform(DPR,0,0,DPR,0,0); }}
window.addEventListener('resize', resize);

let yaw=0.58, pitch=0.58, zoom=1.08, exag=1.35, mode='sat', autoRot=true, showPins=true, timelapse=true, tlPhase=0.2;
let sunAzDeg=135, sunAltDeg=42, sliceRow=18;
let drag=false, lx=0, ly=0, globeSpin=0;

function drawProfile() {{
  const N = DATA.N, pw = profCv.width, ph = profCv.height;
  pCtx.clearRect(0,0,pw,ph);
  // 网格线
  pCtx.strokeStyle = 'rgba(76,201,240,0.16)'; pCtx.lineWidth = 1;
  [4500, 6000, 7500, 8800].forEach(h => {{
    const y = ph - 14 - (h - 4000)/5000 * (ph - 26);
    pCtx.beginPath(); pCtx.moveTo(28, y); pCtx.lineTo(pw-6, y); pCtx.stroke();
    pCtx.fillStyle = '#7c93ba'; pCtx.font = '9.5px sans-serif'; pCtx.fillText((h/1000).toFixed(1)+'k', 2, y+3);
  }});
  // 剖面曲线填充
  let rowMax = 0, maxCol = 0;
  pCtx.beginPath();
  for(let c=0; c<N; c++) {{
    const elev = DATA.m[sliceRow*N + c];
    if(elev > rowMax) {{ rowMax = elev; maxCol = c; }}
    const x = 30 + (c/(N-1))*(pw - 38);
    const y = ph - 14 - (elev - 4000)/5000 * (ph - 26);
    if(c===0) pCtx.moveTo(x, y); else pCtx.lineTo(x, y);
  }}
  pCtx.strokeStyle = '#4cc9f0'; pCtx.lineWidth = 2; pCtx.stroke();
  pCtx.lineTo(pw-8, ph-14); pCtx.lineTo(30, ph-14); pCtx.closePath();
  const gr = pCtx.createLinearGradient(0, 10, 0, ph-14);
  gr.addColorStop(0, 'rgba(76,201,240,0.42)'); gr.addColorStop(1, 'rgba(76,201,240,0.03)');
  pCtx.fillStyle = gr; pCtx.fill();

  const mx = 30 + (maxCol/(N-1))*(pw - 38);
  const my = ph - 14 - (rowMax - 4000)/5000 * (ph - 26);
  pCtx.fillStyle = '#f5b74c'; pCtx.beginPath(); pCtx.arc(mx, my, 3.5, 0, Math.PI*2); pCtx.fill();
  pCtx.font = 'bold 10px "Microsoft YaHei"'; pCtx.fillText(`剖面最高 ${{rowMax}}m`, Math.min(pw-82, Math.max(32, mx-24)), Math.max(12, my-6));

  const lat = (27.998 - (sliceRow/(N-1))*(27.998 - 27.88)).toFixed(3);
  document.getElementById('vSliceLat').textContent = lat + '°N';
}}

function drawMiniGlobe() {{
  const gw = gCv.width, gh = gCv.height, cx = gw/2, cy = gh/2, r = gw*0.44;
  gCtx.clearRect(0,0,gw,gh);
  const ocean = gCtx.createRadialGradient(cx-r*0.35, cy-r*0.35, 4, cx, cy, r);
  ocean.addColorStop(0, '#2a85e5'); ocean.addColorStop(0.7, '#0f3c82'); ocean.addColorStop(1, '#04122a');
  gCtx.fillStyle = ocean; gCtx.beginPath(); gCtx.arc(cx, cy, r, 0, Math.PI*2); gCtx.fill();
  // 经纬线示意
  gCtx.strokeStyle = 'rgba(130,200,255,0.22)'; gCtx.lineWidth = 0.8;
  for(let k=-2; k<=2; k++) {{
    gCtx.beginPath(); gCtx.ellipse(cx, cy, r*Math.abs(Math.sin(globeSpin + k*0.6)), r, 0, 0, Math.PI*2); gCtx.stroke();
  }}
  // 欧亚轮廓示意
  gCtx.fillStyle = 'rgba(56,175,112,0.58)';
  gCtx.beginPath(); gCtx.ellipse(cx+4, cy-11, 24, 15, -0.2, 0, Math.PI*2); gCtx.fill();
  // 珠峰闪光点 (北纬28度)
  const px = cx + 8, py = cy - r*Math.sin(28*Math.PI/180);
  const pulse = 3.5 + Math.sin(globeSpin*6)*2;
  gCtx.strokeStyle = '#f5b74c'; gCtx.lineWidth = 1.5;
  gCtx.beginPath(); gCtx.arc(px, py, pulse, 0, Math.PI*2); gCtx.stroke();
  gCtx.fillStyle = '#f5b74c'; gCtx.beginPath(); gCtx.arc(px, py, 2.5, 0, Math.PI*2); gCtx.fill();
}}

function draw() {{
  // 天空随太阳高度角变色（低角度呈现出壮丽“日照金山”晚霞氛围！）
  const golden = Math.max(0, 1 - (sunAltDeg - 6)/22); // 0(正午) -> 1(日出日落)
  const skyGrad = ctx.createRadialGradient(W*0.5, H*0.22, 20, W*0.5, H*0.5, Math.max(W,H)*0.8);
  const skyR = Math.round(18 + golden*46), skyG = Math.round(38 + golden*18), skyB = Math.round(78 - golden*22);
  skyGrad.addColorStop(0, `rgb(${{skyR}},${{skyG}},${{skyB}})`);
  skyGrad.addColorStop(0.65, '#071022'); skyGrad.addColorStop(1, '#030712');
  ctx.fillStyle = skyGrad; ctx.fillRect(0,0,W,H);

  const N = DATA.N;
  const cy=Math.cos(yaw), sy=Math.sin(yaw), cp=Math.cos(pitch), sp=Math.sin(pitch);
  const scale = Math.min(W,H)*0.55*zoom;
  const pts = new Array(N*N);
  const span = Math.max(1, DATA.maxM - DATA.minM);

  for(let r=0; r<N; r++) {{
    const z0 = (r/(N-1)-0.5)*2.0;
    for(let c=0; c<N; c++) {{
      const idx = r*N+c;
      const x0 = (c/(N-1)-0.5)*2.0;
      const y0 = ((DATA.m[idx] - DATA.minM)/span - 0.35) * 0.44 * exag;
      const x1 = x0*cy - z0*sy, z1 = x0*sy + z0*cy;
      const y2 = y0*cp - z1*sp, z2 = y0*sp + z1*cp;
      const f = 4.3 / (4.3 - z2);
      pts[idx] = [W*0.5 + x1*f*scale, H*0.54 - y2*f*scale, z2];
    }}
  }}

  // 实时太阳方向向量
  const az = sunAzDeg * Math.PI / 180, alt = sunAltDeg * Math.PI / 180;
  const lxV = Math.cos(alt)*Math.cos(az), lyV = Math.sin(alt), lzV = Math.cos(alt)*Math.sin(az);
  const tintR = 1.0 + golden*0.36, tintG = 1.0 + golden*0.04, tintB = 1.0 - golden*0.32;

  const rStart = (cy >= 0) ? 0 : N-2, rEnd = (cy >= 0) ? N-1 : -1, rStep = (cy >= 0) ? 1 : -1;
  const cStart = (sy >= 0) ? N-2 : 0, cEnd = (sy >= 0) ? -1 : N-1, cStep = (sy >= 0) ? -1 : 1;
  const srcRGB = mode === 'hypso' ? DATA.hyp : DATA.sat;

  for(let r=rStart; r!==rEnd; r+=rStep) {{
    for(let c=cStart; c!==cEnd; c+=cStep) {{
      const idx = r*N+c;
      const p00=pts[idx], p10=pts[idx+1], p11=pts[idx+N+1], p01=pts[idx+N];
      ctx.beginPath();
      ctx.moveTo(p00[0],p00[1]); ctx.lineTo(p10[0],p10[1]);
      ctx.lineTo(p11[0],p11[1]); ctx.lineTo(p01[0],p01[1]);
      ctx.closePath();

      const dot = (DATA.nx[idx]*lxV + DATA.ny[idx]*lyV + DATA.nz[idx]*lzV) / 100.0;
      // 柔和环境光 + 太阳直射
      const shade = 0.34 + 0.88 * Math.max(0, dot);
      const base = idx * 3;
      const cr = Math.min(255, Math.round(srcRGB[base] * shade * tintR));
      const cg = Math.min(255, Math.round(srcRGB[base+1] * shade * tintG));
      const cb = Math.min(255, Math.round(srcRGB[base+2] * shade * tintB));
      const colStr = `rgb(${{cr}},${{cg}},${{cb}})`;

      if(mode === 'wire') {{
        ctx.strokeStyle = colStr; ctx.lineWidth = 0.75; ctx.stroke();
      }} else {{
        ctx.fillStyle = colStr; ctx.fill();
        ctx.strokeStyle = colStr; ctx.lineWidth = 0.45; ctx.stroke();
      }}
    }}
  }}

  // 叠加实时东西海拔剖面青色激光线！
  ctx.save();
  ctx.strokeStyle = '#4cc9f0'; ctx.lineWidth = 2.4;
  ctx.shadowColor = 'rgba(76,201,240,0.8)'; ctx.shadowBlur = 8;
  ctx.beginPath();
  for(let c=0; c<N; c++) {{
    const p = pts[sliceRow*N + c];
    if(c===0) ctx.moveTo(p[0], p[1]-1); else ctx.lineTo(p[0], p[1]-1);
  }}
  ctx.stroke();
  ctx.restore();

  // 标注 5 大真实喜马拉雅地标
  if(showPins) {{
    for(const pin of DATA.pins) {{
      const p = pts[pin.r*N + pin.c];
      ctx.strokeStyle = pin.col; ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(p[0], p[1]-28); ctx.stroke();
      ctx.fillStyle = pin.col; ctx.beginPath(); ctx.arc(p[0], p[1], 3.8, 0, Math.PI*2); ctx.fill();
      ctx.font = 'bold 12px "Microsoft YaHei"'; ctx.textAlign = 'center';
      ctx.fillStyle = '#071124';
      const txt = pin.name.includes('珠穆朗玛') ? `${{pin.name}} (实测8848m·网格${{pin.elev}}m)` : `${{pin.name}} (${{pin.elev}}m)`;
      const tw = ctx.measureText(txt).width + 10;
      ctx.fillRect(p[0]-tw/2, p[1]-47, tw, 19);
      ctx.strokeStyle = pin.col; ctx.lineWidth = 1; ctx.strokeRect(p[0]-tw/2, p[1]-47, tw, 19);
      ctx.fillStyle = pin.col; ctx.fillText(txt, p[0], p[1]-33);
    }}
  }}
}}

function loop() {{
  if(autoRot) yaw += 0.0038;
  if(timelapse) {{
    tlPhase = (tlPhase + 0.0022) % 1.0; // 日出东升(85°) -> 正午高悬(180°) -> 日落西斜日照金山(268°)
    sunAzDeg = Math.round(82 + tlPhase * 190);
    sunAltDeg = Math.round(9 + Math.sin(tlPhase * Math.PI) * 58);
    sSunAz.value = sunAzDeg; vSunAz.textContent = sunAzDeg + '°';
    sSunAlt.value = sunAltDeg; vSunAlt.textContent = sunAltDeg + '°';
    const nextRow = Math.round(12 + (0.5 - 0.5*Math.cos(tlPhase * Math.PI * 4)) * 66);
    if(nextRow !== sliceRow) {{ sliceRow = nextRow; sSlice.value = sliceRow; drawProfile(); }}
    hudSun.textContent = sunAltDeg <= 20
      ? (tlPhase < 0.5 ? '🌅 延时演播：黎明破晓 · 晨光初染珠穆朗玛东壁！' : '🌇 延时演播：日照金山 · 夕阳金光点燃珠峰与洛子峰西壁！')
      : `☀️ 延时演播：日光正午巡礼（太阳高度 ${{sunAltDeg}}° · 青色剖面线自动扫描山脊海拔）`;
  }}
  globeSpin += 0.015;
  draw();
  drawMiniGlobe();
  requestAnimationFrame(loop);
}}

cv.onpointerdown = e => {{ drag=true; lx=e.clientX; ly=e.clientY; autoRot=false; bAuto.classList.remove('active'); }};
window.onpointerup = () => drag=false;
window.onpointermove = e => {{ if(!drag) return; yaw += (e.clientX-lx)*0.0075; pitch = Math.max(0.18, Math.min(1.42, pitch+(e.clientY-ly)*0.0075)); lx=e.clientX; ly=e.clientY; }};
cv.onwheel = e => {{ e.preventDefault(); zoom = Math.max(0.55, Math.min(2.3, zoom*(e.deltaY>0?0.92:1.08))); }};

const setMode = m => {{ mode=m; mSat.classList.toggle('active',m==='sat'); mHyp.classList.toggle('active',m==='hypso'); mWire.classList.toggle('active',m==='wire'); }};
mSat.onclick=()=>setMode('sat'); mHyp.onclick=()=>setMode('hypso'); mWire.onclick=()=>setMode('wire');
bPins.onclick=()=>{{ showPins=!showPins; bPins.classList.toggle('active',showPins); }};
bAuto.onclick=()=>{{ autoRot=!autoRot; bAuto.classList.toggle('active',autoRot); }};
bTimelapse.onclick=()=>{{ timelapse=!timelapse; bTimelapse.classList.toggle('active',timelapse); bTimelapse.textContent=timelapse?'🎬 日照金山延时大片':'▶ 开启延时大片'; }};
bGolden.onclick=()=>{{
  timelapse=false; bTimelapse.classList.remove('active'); bTimelapse.textContent='▶ 开启延时大片';
  const isG = sunAltDeg <= 16;
  if(isG) {{ sunAltDeg=42; sunAzDeg=135; bGolden.classList.remove('active'); hudSun.textContent='☀ 实时光照：正午雪峰 · 拖动太阳高度角可重现【日照金山】！'; }}
  else {{ sunAltDeg=12; sunAzDeg=252; bGolden.classList.add('active'); hudSun.textContent='🌅 实时光照：日照金山模式（低角度夕阳金光照亮珠峰与洛子峰西壁！）'; }}
  sSunAlt.value=sunAltDeg; vSunAlt.textContent=sunAltDeg+'°'; sSunAz.value=sunAzDeg; vSunAz.textContent=sunAzDeg+'°';
}};
bReset.onclick=()=>{{ yaw=0.58; pitch=0.58; zoom=1.08; exag=1.35; sExag.value=1.35; vExag.textContent='1.35×'; }};
sSunAz.oninput=e=>{{ timelapse=false; bTimelapse.classList.remove('active'); sunAzDeg=parseInt(e.target.value); vSunAz.textContent=sunAzDeg+'°'; }};
sSunAlt.oninput=e=>{{ timelapse=false; bTimelapse.classList.remove('active'); sunAltDeg=parseInt(e.target.value); vSunAlt.textContent=sunAltDeg+'°'; bGolden.classList.toggle('active', sunAltDeg<=16); }};
sExag.oninput=e=>{{ exag=parseFloat(e.target.value); vExag.textContent=exag.toFixed(2)+'×'; }};
sSlice.oninput=e=>{{ timelapse=false; bTimelapse.classList.remove('active'); sliceRow=parseInt(e.target.value); drawProfile(); }};

resize(); drawProfile(); loop();
</script>
</body>
</html>"""
    HTML_OUT.write_text(html, encoding="utf-8")
    print(f"[OK] 离线 3D 珠峰数字孪生 v2.0 已生成: {HTML_OUT} ({HTML_OUT.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    dem, rgb_img, meta = fetch_real_dem_and_sentinel()
    save_comparison_png(dem, rgb_img, meta)
    build_offline_3d_html(dem, rgb_img, meta)
