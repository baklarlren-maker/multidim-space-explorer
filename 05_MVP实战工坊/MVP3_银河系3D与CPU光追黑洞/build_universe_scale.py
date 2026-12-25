#!/usr/bin/env python3
"""
MVP #3 旗舰升级版：地球 → 月球 → 太阳与八大行星 → 小行星带 → 柯伊伯带/奥尔特云 →
ESA Gaia DR3 3,500 颗真实近邻恒星 → 银河系(含人马座A*) → 本星系群(仙女座M31) →
拉尼亚凯亚超星系团 → 930亿光年可观测宇宙大尺度纤维网！

特性：
  - 纯原生零 CDN 单文件离线运行（Intel 核显浏览器 60fps 丝滑）
  - 鼠标滚轮 / 底部对数标尺无缝跨 20 个数量级连续放大与缩小
  - 一键瞬移 10 大宇宙尺度 + 一键全自动“宇宙升维巡航” + 八大行星/经典天体点击百科卡片
  - 内嵌本地真实 ESA Gaia DR3 3,500 颗恒星三维坐标与真实 BP-RP 黑体色温

运行方式：
  uv run --python 3.12 --with numpy python build_universe_scale.py
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np

OUT_DIR = Path(__file__).resolve().parent
ROOT_DIR = OUT_DIR.parent.parent
GAIA_CSV = ROOT_DIR / "raw" / "astronomy" / "gaia_dr3_real_stars.csv"
FALLBACK_CSV = OUT_DIR / "gaia_dr3_real_stars.csv"
HTML_OUT = OUT_DIR / "宇宙全尺度漫游_地球到可观测宇宙.html"


def bp_rp_to_hex(bp_rp: float) -> str:
    x = max(-0.4, min(3.5, bp_rp))
    r = int(np.interp(x, [-0.4, 0.2, 0.8, 1.5, 2.5, 3.5], [150, 215, 255, 255, 255, 255]))
    g = int(np.interp(x, [-0.4, 0.2, 0.8, 1.5, 2.5, 3.5], [190, 230, 245, 200, 145, 105]))
    b = int(np.interp(x, [-0.4, 0.2, 0.8, 1.5, 2.5, 3.5], [255, 255, 222, 138, 86, 66]))
    return f"#{r:02x}{g:02x}{b:02x}"


def load_gaia_stars() -> list[list]:
    csv_path = GAIA_CSV if GAIA_CSV.exists() else FALLBACK_CSV
    if not csv_path.exists():
        raise FileNotFoundError(f"未找到 Gaia 真实星表：{csv_path}")
    stars = []
    with csv_path.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            x = float(row["x_ly"])
            y = float(row["y_ly"])
            z = float(row["z_ly"])
            gmag = float(row["g_mag"])
            bprp = float(row["bp_rp"])
            dist = float(row["dist_ly"])
            sz = round(max(1.0, min(5.4, (11.2 - gmag) * 0.44)), 2)
            stars.append([round(x, 1), round(y, 1), round(z, 1), sz, bp_rp_to_hex(bprp), round(dist, 1), round(gmag, 2)])
    return stars


def build_html(gaia_stars: list[list]) -> str:
    gaia_json = json.dumps(gaia_stars, separators=(",", ":"))
    star_count = len(gaia_stars)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width,initial-scale=1.0" />
<title>宇宙全尺度 3D 交互漫游 · 从地球与八大行星到银河系与930亿光年可观测宇宙</title>
<style>
  :root {{
    --bg:#03060f; --panel:#0b1224; --panel2:#111c36; --border:#21355e;
    --text:#e8f0ff; --muted:#8fa5cc; --cyan:#4cc9f0; --gold:#f5b74c; --violet:#b084ff; --green:#38d39f; --coral:#ff6b7a;
  }}
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{
    font-family:"Microsoft YaHei","PingFang SC",system-ui,sans-serif;
    background:var(--bg); color:var(--text); height:100vh; overflow:hidden;
    display:flex; flex-direction:column; user-select:none;
  }}
  header {{
    height:52px; padding:0 18px; background:rgba(10,16,32,0.95);
    border-bottom:1px solid var(--border); display:flex; align-items:center;
    justify-content:space-between; gap:12px; flex-shrink:0; z-index:20;
  }}
  .brand {{ display:flex; align-items:center; gap:10px; }}
  .brand h1 {{ font-size:14.5px; font-weight:700; letter-spacing:0.2px; white-space:nowrap; }}
  .brand h1 span {{ color:var(--cyan); }}
  .badge {{ font-size:10.5px; padding:2px 7px; border-radius:99px; background:rgba(76,201,240,0.14); border:1px solid rgba(76,201,240,0.4); color:var(--cyan); white-space:nowrap; }}
  .top-actions {{ display:flex; align-items:center; gap:5px; flex-wrap:nowrap; }}
  button {{
    background:#152342; color:var(--text); border:1px solid #2b4475;
    padding:4px 8px; border-radius:7px; cursor:pointer; font-size:11.5px;
    transition:all 0.15s ease; font-family:inherit; white-space:nowrap;
  }}
  button:hover {{ border-color:var(--cyan); background:#1b2e56; }}
  button.active {{ background:var(--cyan); color:#041022; border-color:var(--cyan); font-weight:700; }}
  button.gold-btn {{ background:rgba(245,183,76,0.15); border-color:rgba(245,183,76,0.55); color:var(--gold); font-weight:700; }}
  button.gold-btn.active {{ background:var(--gold); color:#1a1002; }}

  .workspace {{
    flex:1; display:grid; grid-template-columns:228px 1fr 330px; min-height:0; position:relative;
  }}

  /* 左侧尺度电梯 */
  .sidebar-left {{
    background:rgba(9,15,30,0.94); border-right:1px solid var(--border);
    display:flex; flex-direction:column; overflow-y:auto; padding:10px 8px; gap:5px;
  }}
  .sec-title {{
    font-size:11px; color:var(--muted); text-transform:uppercase; letter-spacing:1px;
    padding:4px 8px 2px; display:flex; justify-content:space-between; align-items:center;
  }}
  .portal-btn {{
    width:100%; text-align:left; padding:8px 10px; border-radius:9px;
    background:#0f1930; border:1px solid #1d2f54; display:flex; flex-direction:column; gap:2px;
  }}
  .portal-btn:hover {{ background:#162547; border-color:#3a5e9e; }}
  .portal-btn.active {{
    background:linear-gradient(135deg, rgba(76,201,240,0.2), rgba(176,132,255,0.16));
    border-color:var(--cyan); box-shadow:0 0 14px rgba(76,201,240,0.18);
  }}
  .portal-top {{ display:flex; justify-content:space-between; align-items:center; font-size:12.5px; font-weight:700; }}
  .portal-sub {{ font-size:11px; color:var(--muted); }}
  .portal-btn.active .portal-sub {{ color:#c6e7ff; }}
  .tag-real {{ font-size:10px; padding:1px 5px; border-radius:4px; background:rgba(56,211,159,0.18); color:var(--green); border:1px solid rgba(56,211,159,0.4); }}

  /* 中央宇宙画布区 */
  .stage {{ position:relative; display:block; min-width:0; min-height:0; height:100%; overflow:hidden; background:#02050c; }}
  #cv {{ position:absolute; inset:0; width:100%; height:100%; display:block; cursor:grab; }}
  #cv:active {{ cursor:grabbing; }}

  /* 左上角实时尺度仪 HUD */
  .hud-scale {{
    position:absolute; left:14px; top:12px; pointer-events:none;
    background:rgba(8,14,28,0.82); backdrop-filter:blur(8px);
    border:1px solid rgba(76,201,240,0.32); border-radius:11px;
    padding:10px 14px; min-width:255px;
  }}
  .hud-realm {{ font-size:14.5px; font-weight:700; color:#fff; display:flex; align-items:center; gap:7px; }}
  .hud-span {{ font-size:12.5px; color:var(--cyan); font-weight:700; margin-top:4px; }}
  .hud-meta {{ font-size:11.5px; color:var(--muted); margin-top:3px; line-height:1.5; }}
  .hud-bar-wrap {{ margin-top:7px; height:4px; background:#182848; border-radius:99px; overflow:hidden; }}
  .hud-bar-fill {{ height:100%; background:linear-gradient(90deg, var(--green), var(--cyan), var(--violet), var(--gold)); width:10%; transition:width 0.1s; }}

  /* 右上角快捷天体点选条 */
  .planet-chips {{
    position:absolute; right:14px; top:12px; max-width:440px;
    display:flex; flex-wrap:wrap; justify-content:flex-end; gap:5px; z-index:10;
  }}
  .chip {{
    font-size:11.5px; padding:4px 9px; border-radius:99px;
    background:rgba(12,20,38,0.84); border:1px solid #2b4474; color:#cfe0ff;
    cursor:pointer; backdrop-filter:blur(6px);
  }}
  .chip:hover {{ border-color:var(--gold); color:#fff; }}
  .chip.selected {{ background:var(--gold); color:#1a1002; border-color:var(--gold); font-weight:700; }}

  /* 底部连续缩放标尺控制台 */
  .bottom-dock {{
    position:absolute; left:14px; right:14px; bottom:12px;
    background:rgba(9,16,32,0.88); backdrop-filter:blur(10px);
    border:1px solid #263e6c; border-radius:12px; padding:9px 14px;
    display:flex; flex-direction:column; gap:6px; z-index:10;
  }}
  .dock-row {{ display:flex; align-items:center; gap:10px; font-size:12px; }}
  .dock-row input[type=range] {{ flex:1; accent-color:var(--cyan); cursor:pointer; height:6px; }}
  .scale-ticks {{ display:flex; justify-content:space-between; font-size:10.5px; color:var(--muted); padding:0 2px; }}
  .scale-ticks span {{ cursor:pointer; }}
  .scale-ticks span:hover {{ color:var(--cyan); }}
  .dock-controls {{ display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; font-size:11.5px; color:var(--muted); }}

  /* 右侧百科与认知面板 */
  .sidebar-right {{
    background:rgba(10,16,32,0.95); border-left:1px solid var(--border);
    padding:12px 14px; overflow-y:auto; display:flex; flex-direction:column; gap:10px;
  }}
  .card {{
    background:var(--panel2); border:1px solid #233a66; border-radius:10px; padding:11px 12px;
    display:flex; flex-direction:column; gap:7px;
  }}
  .card-title {{ font-size:13.5px; font-weight:700; color:#fff; display:flex; justify-content:space-between; align-items:center; }}
  .card-sub {{ font-size:11.5px; color:var(--cyan); }}
  .card p {{ font-size:12.2px; line-height:1.68; color:#cedbf4; }}
  .kv-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:6px; }}
  .kv {{ background:#0b1428; border:1px solid #1e325a; border-radius:7px; padding:6px 8px; }}
  .kv-k {{ font-size:10.5px; color:var(--muted); }}
  .kv-v {{ font-size:12.5px; font-weight:700; color:var(--gold); margin-top:2px; }}
  .aha-box {{
    background:linear-gradient(135deg, rgba(76,201,240,0.12), rgba(56,211,159,0.08));
    border:1px solid rgba(76,201,240,0.35); border-radius:9px; padding:9px 11px;
    font-size:12px; line-height:1.62; color:#dff6ff;
  }}
  .aha-box b {{ color:var(--cyan); }}
  .legend-row {{ display:flex; align-items:center; gap:6px; font-size:11.5px; color:#c4d6f5; }}
  .dot {{ width:9px; height:9px; border-radius:50%; display:inline-block; flex-shrink:0; }}

  @media (max-width: 1120px) {{
    .workspace {{ grid-template-columns:190px 1fr 270px; }}
  }}
</style>
</head>
<body>
<header>
  <div class="brand">
    <h1>宇宙全尺度 3D 漫游 · <span>地球→八大行星→银河系→可观测宇宙</span></h1>
    <span class="badge">ESA Gaia 真实 {star_count} 星</span>
  </div>
  <div class="top-actions">
    <button id="btnTour" class="gold-btn">🚀 一键宇宙巡航</button>
    <button id="btnRevTour">🔁 返航</button>
    <button id="btnVoice">🎙️ 旁白:关</button>
    <button id="btnZoomIn">＋放大</button>
    <button id="btnZoomOut">－缩小</button>
    <button id="btnOrbits" class="active">轨道</button>
    <button id="btnLabels" class="active">标注</button>
    <button id="btnReset">复位</button>
  </div>
</header>

<div class="workspace">
  <!-- 左侧：10级尺度电梯 -->
  <aside class="sidebar-left" id="portalList">
    <div class="sec-title"><span>🌌 10 大宇宙尺度瞬移</span><span>10⁷→10²⁷m</span></div>
  </aside>

  <!-- 中央：全尺度 3D 画布 -->
  <section class="stage">
    <canvas id="cv"></canvas>

    <div class="hud-scale">
      <div class="hud-realm" id="hudRealm">① 地球与月球</div>
      <div class="hud-span" id="hudSpan">画面跨度：约 80 万公里</div>
      <div class="hud-meta" id="hudMeta">数量级：10⁸.⁹ 米 · 光穿越画面需 2.7 秒</div>
      <div class="hud-bar-wrap"><div class="hud-bar-fill" id="hudBar"></div></div>
    </div>

    <div class="planet-chips" id="planetChips"></div>

    <div class="bottom-dock">
      <div id="tourCaption" style="font-size:12.5px;font-weight:700;color:#fff3d1;text-align:center;padding-bottom:2px;">🌍 欢迎登船！地球与月球正实时公转，点击上方【🚀 一键宇宙巡航】自动飞越八大行星→银河系→930亿光年可观测宇宙！</div>
      <div class="dock-row">
        <span style="color:var(--green);font-weight:700;white-space:nowrap;">🔎 放大 (地球)</span>
        <input type="range" id="scaleSlider" min="0" max="10" step="0.005" value="0.45" />
        <span style="color:var(--gold);font-weight:700;white-space:nowrap;">🔭 缩小 (宇宙)</span>
      </div>
      <div class="scale-ticks" id="scaleTicks"></div>
      <div class="dock-controls">
        <span>🖱️ <b>滚轮</b>无级放大/缩小 · <b>左键拖拽</b> 360° 立体旋转 · <b>点击天体/上方胶囊</b>查看详情</span>
        <span style="display:flex;align-items:center;gap:6px;">
          公转倍速：
          <button id="spd0" style="padding:2px 7px;">暂停</button>
          <button id="spd1" class="active" style="padding:2px 7px;">1×</button>
          <button id="spd5" style="padding:2px 7px;">5×</button>
          <button id="spd20" style="padding:2px 7px;">20×</button>
        </span>
      </div>
    </div>
  </section>

  <!-- 右侧：实时天体与尺度百科 -->
  <aside class="sidebar-right">
    <div class="card">
      <div class="card-title"><span id="infoName">地球 (Earth)</span><span class="card-sub" id="infoType">岩石类地行星</span></div>
      <p id="infoDesc"></p>
      <div class="kv-grid" id="infoGrid"></div>
    </div>

    <div class="aha-box" id="infoAha"></div>

    <div class="card">
      <div class="card-title"><span>🔭 当前尺度观察指南</span></div>
      <p id="scaleGuide"></p>
    </div>

    <div class="card">
      <div class="card-title"><span>🎨 真实光谱与结构图例</span></div>
      <div class="legend-row"><span class="dot" style="background:#9bc4ff;"></span><span>蓝白 O/B/A 型热星 (10,000K+, 如天狼星/织女星)</span></div>
      <div class="legend-row"><span class="dot" style="background:#fff4d8;"></span><span>黄白 F/G 型恒星 (5,800K, 太阳所在光谱型)</span></div>
      <div class="legend-row"><span class="dot" style="background:#ff9f5a;"></span><span>橙红 K/M 型巨星与红矮星 (3,000~4,500K)</span></div>
      <div class="legend-row"><span class="dot" style="background:#ff5fa8;"></span><span>银河旋臂 H-II 电离氢恒星诞生星云</span></div>
      <div class="legend-row"><span class="dot" style="background:#f5b74c;"></span><span>引力中心 / 巨引源 / 宇宙大尺度纤维节点</span></div>
    </div>
  </aside>
</div>

<script>
// ======================== 真实 ESA Gaia DR3 3,500 颗恒星数据 ========================
const GAIA_STARS = {gaia_json};

// ======================== 10 大宇宙尺度定义 (对数坐标 S: 0.0 -> 10.0) ========================
// S 映射到画面等效直径 D_meters = 10^(7.2 + S * 1.98)
// S=0.45 -> ~1.2e8 m (地月局部) | S=2.8 -> ~5e11 m (内太阳系) | S=4.3 -> ~5e12 m (八大行星)
// S=6.5 -> ~1.2e18 m (130光年 Gaia) | S=7.7 -> ~1e21 m (10万光年银河) | S=9.9 -> ~8.8e26 m (930亿光年可观测宇宙)
const PORTALS = [
  {{ id:'earth', s:0.45, name:'① 地球与月球', sub:'地月系统 · 38.4万 km', pitch:0.32, yaw:0.4, body:'earth',
     guide:'你正悬停在近地轨道与地月系之间。蓝色地球外围可见国际空间站 (ISS) 低轨道、地球同步卫星带以及 38.4 万公里外绕地公转的月球。向外滚动滚轮即可退离地球，俯瞰整个太阳系！' }},
  {{ id:'sun', s:1.45, name:'② 太阳与日冕', sub:'恒星中心 · 139万 km', pitch:0.25, yaw:0.2, body:'sun',
     guide:'太阳占据太阳系 99.86% 的总质量，直径约 139.2 万公里（可横向排下 109 个地球）。画面右下角的微尘便是水星与地球的相对比例参考。' }},
  {{ id:'inner', s:2.75, name:'③ 内太阳系四行星', sub:'水/金/地/火 + 小行星带', pitch:0.62, yaw:0.5, body:'mars',
     guide:'四颗岩石行星（水星、金星、地球、火星）紧贴太阳公转，外围是火星与木星之间的主小行星带。点击画布或右上角胶囊即可聚焦查看金星、火星等任意行星的硬核参数！' }},
  {{ id:'outer', s:4.25, name:'④ 外太阳系与气态巨行星', sub:'木星/土星光环/天/海王星', pitch:0.58, yaw:0.7, body:'saturn',
     guide:'跨越小行星带进入冰冷的外太阳系：条纹与大红斑显著的木星（附4颗伽利略卫星）、拥有壮丽冰晶光环的土星、横躺自转的天王星、深蓝风暴海王星以及外围柯伊伯带！' }},
  {{ id:'oort', s:5.40, name:'⑤ 太阳系全景与奥尔特云', sub:'旅行者1号 → 1.5 光年边界', pitch:0.48, yaw:0.9, body:'oort',
     guide:'八大行星全部缩成中心亮点！人类飞得最远的探测器“旅行者1号”飞了近半个世纪才刚冲出日球层顶（~165 AU），距离包裹太阳系的球形奥尔特彗星云外缘还有数万年航程。' }},
  {{ id:'gaia', s:6.55, name:'⑥ 太阳邻域 · 真实恒星', sub:'ESA Gaia DR3 真实3500星', pitch:0.42, yaw:0.35, body:'gaia', real:true,
     guide:'这里每一颗星点都来自欧洲航天局 Gaia DR3 卫星的真实三维测距与光谱色温！你可以看到 4.4 光年外的半人马座α（三体母星原型）、8.6 光年外的最亮恒星天狼星、牛郎星与织女星。' }},
  {{ id:'milkyway', s:7.75, name:'⑦ 银河系全景', sub:'直径 10 万光年 · 人马座A*', pitch:0.78, yaw:0.4, body:'milkyway',
     guide:'由 2,000~4,000 亿颗恒星组成的棒旋星系。中心闪耀着 430 万倍太阳质量的超大质量黑洞人马座 A*；我们的整个太阳系与刚才 3,500 颗 Gaia 恒星，只是猎户旋臂边缘一个微小的青色光点！' }},
  {{ id:'localgroup', s:8.65, name:'⑧ 本星系群', sub:'银河系 × 仙女座 M31 (254万光年)', pitch:0.45, yaw:0.6, body:'andromeda',
     guide:'在 1,000 万光年尺度下，银河系与 254 万光年外更庞大的仙女座大星系（M31，约 1 万亿颗恒星）正以每秒 110 公里相互奔赴，预计 45 亿年后合并成“银河仙女座椭圆星系”。' }},
  {{ id:'laniakea', s:9.35, name:'⑨ 拉尼亚凯亚超星系团', sub:'5.2 亿光年 · 巨引源星流', pitch:0.50, yaw:0.25, body:'laniakea',
     guide:'包含约 10 万个星系的羽毛状宇宙流域（夏威夷语意为“无尽的天堂”）。无数星系顺着引力流线汇聚向神秘的“巨引源”，整个本星系群在这里只是一粒不起眼的尘埃。' }},
  {{ id:'universe', s:9.92, name:'⑩ 可观测宇宙纤维网', sub:'直径 930 亿光年 · CMB 视界', pitch:0.38, yaw:0.55, body:'universe',
     guide:'这是人类视界所及的极限：直径 930 亿光年，约 2 万亿个星系在暗物质引力骨架上编织出宛如大脑神经网络的“宇宙网（Cosmic Web）”，最外圈淡金球壳是 138 亿年前宇宙大爆炸留下的微波背景辐射 (CMB)。' }}
];

// ======================== 天体百科数据（八大行星 + 关键宇宙结构） ========================
const BODIES = {{
  earth: {{
    name:'地球 (Earth)', type:'岩石行星 · 太阳系第3颗', sTarget:0.45,
    desc:'人类唯一的家园，太阳系密度最大的行星，拥有液态水海洋、板块构造、保护生命免受太阳风剥离的全球偶极磁场，以及比例异常庞大的天然卫星——月球。',
    kv:[['直径','12,742 km'],['距太阳','1.00 AU (1.5亿km)'],['公转周期','365.25 天'],['表面均温','15 °C']],
    aha:'<b>💡 空间直觉锚点：</b>如果把地球缩成一颗直径 1 厘米的玻璃珠，月球就在 30 厘米外（直径 2.7 毫米），而太阳是一个直径 1.09 米的大火球，远在 117 米之外！'
  }},
  moon: {{
    name:'月球 (Moon)', type:'地球天然卫星', sTarget:0.45,
    desc:'约 45 亿年前一颗火星大小的天体（忒伊亚）撞击原始地球后的碎片凝聚而成。月球强大的潮汐力稳定了地球 23.5° 的自转倾角，造就了温和稳定的四季气候。',
    kv:[['直径','3,474 km (地球27%)'],['距地球','38.44 万 km'],['公转周期','27.32 天(潮汐锁定)'],['光速单程','1.28 秒']],
    aha:'<b>💡 惊人事实：</b>地球和月球之间 38.4 万公里的缝隙，刚好可以把太阳系其余七大行星（水/金/火/木/土/天/海王星）肩并肩全部塞进去！'
  }},
  sun: {{
    name:'太阳 (Sun)', type:'G2V 型黄矮星', sTarget:1.45,
    desc:'太阳系绝对的引力与能量主宰，核心温度高达 1,500 万℃，每秒将约 6 亿吨氢聚变成氦并亏损 400 万吨质量转化为耀眼的光热，已稳定燃烧约 46 亿年。',
    kv:[['直径','139.2 万 km (109×地)'],['质量占比','占全太阳系 99.86%'],['表面温度','5,500 °C'],['光到地球','8 分 20 秒']],
    aha:'<b>💡 尺度震撼：</b>太阳体积能装下 130 万个地球；但放眼全银河系，它只是 2,000 多亿颗恒星中一颗安静的中等黄矮星。'
  }},
  mercury: {{
    name:'水星 (Mercury)', type:'岩石行星 · 太阳系第1颗', sTarget:2.55,
    desc:'离太阳最近、体积最小的行星，几乎没有大气层，布满陨石坑，铁核占半径 85%。昼夜温差冠绝太阳系（白天 +430°C，黑夜 -180°C）。',
    kv:[['直径','4,879 km'],['距太阳','0.39 AU'],['公转周期','88 地球日'],['验证理论','水星近日点进动(广义相对论)']],
    aha:'<b>💡 多维时空关联：</b>正是水星轨道每世纪多出 43 角秒的“近日点进动”，在 1915 年首次证实了爱因斯坦 3+1D 弯曲时空几何！'
  }},
  venus: {{
    name:'金星 (Venus)', type:'岩石行星 · 太阳系第2颗', sTarget:2.65,
    desc:'大小与质量最像地球的“姊妹星”，却陷入失控温室效应：浓密二氧化碳大气使地表气压达地球 92 倍（相当于深海 900 米），温度高达 465°C，能融化铅！且自东向西逆向自转。',
    kv:[['直径','12,104 km (地球95%)'],['距太阳','0.72 AU'],['公转/自转','225天 / -243天(逆转)'],['地表温度','465 °C (太阳系最热)']],
    aha:'<b>💡 反直觉冷知识：</b>金星上“一天（自转243天）”比“一年（公转225天）”还长，而且太阳在金星上是从西边升起的！'
  }},
  mars: {{
    name:'火星 (Mars)', type:'岩石行星 · 太阳系第4颗', sTarget:2.85,
    desc:'表面富含氧化铁而呈现锈红色的沙漠星球。拥有太阳系最高的火山（奥林帕斯山，高 21.9 公里，近珠峰 2.5 倍）和长 4,000 公里的水手谷，是人类深空移民的首选目标。',
    kv:[['直径','6,779 km (地球53%)'],['距太阳','1.52 AU'],['公转周期','687 地球日'],['自转一天','24小时37分 (最像地球)']],
    aha:'<b>💡 火星探险：</b>好奇号、毅力号与我国祝融号均已在火星留下车辙，干涸河床证明几十亿年前火星曾奔腾着液态海洋。'
  }},
  jupiter: {{
    name:'木星 (Jupiter)', type:'气态巨行星 · 太阳系第5颗', sTarget:4.05,
    desc:'太阳系真正的“老大哥”，质量是其余七大行星总和的 2.5 倍！标志性的“大红斑”是一场已狂吹至少 350 年、能吞下两个地球的超级反气旋风暴。',
    kv:[['直径','139,820 km (11×地)'],['距太阳','5.20 AU'],['公转/自转','11.86年 / 9.9小时'],['已知卫星','95 颗 (含木卫二冰下海)']],
    aha:'<b>💡 地球保镖：</b>木星强大引力替地球弹开或吞噬了大量闯入内太阳系的长周期彗星；其卫星木卫二（欧罗巴）冰壳下藏着比地球还深的液态咸水海洋。'
  }},
  saturn: {{
    name:'土星 (Saturn)', type:'气态巨行星 · 太阳系第6颗', sTarget:4.25,
    desc:'太阳系颜值巅峰！标志性光环宽达 28 万公里，却薄如纸片（平均厚度仅 10~100 米），由亿万块纯水冰与岩石碎块组成；土星平均密度仅 0.687 g/cm³，比水还轻！',
    kv:[['直径','116,460 km (9.1×地)'],['距太阳','9.58 AU'],['公转周期','29.45 地球年'],['著名卫星','土卫六泰坦 (浓厚大气+甲烷湖)']],
    aha:'<b>💡 物理奇观：</b>如果你找到一个足够大的超级浴缸，土星是太阳系唯一能“浮在水面上”的行星！'
  }},
  uranus: {{
    name:'天王星 (Uranus)', type:'冰巨星 · 太阳系第7颗', sTarget:4.45,
    desc:'因大气甲烷吸收红光而呈淡青色的冰巨星。它拥有太阳系最古怪的姿态——自转轴倾斜高达 97.8°，几乎是“横躺在轨道平面上打滚”绕太阳公转。',
    kv:[['直径','50,724 km (4×地)'],['距太阳','19.2 AU'],['公转周期','84 地球年'],['大气最低温','-224 °C (太阳系最低)']],
    aha:'<b>💡 极端季节：</b>由于躺着公转，天王星南北两极各自会经历长达 42 年的连续极昼和 42 年的连续极夜！'
  }},
  neptune: {{
    name:'海王星 (Neptune)', type:'冰巨星 · 太阳系第8颗', sTarget:4.60,
    desc:'人类历史上第一颗“用纯数学笔尖算出来”才被望远镜找到的行星（1846年）！刮着太阳系最狂暴的超音速风暴，风速高达每小时 2,100 公里。',
    kv:[['直径','49,244 km (3.9×地)'],['距太阳','30.05 AU (45亿km)'],['公转周期','164.8 地球年'],['光到海王星','4.16 小时']],
    aha:'<b>💡 数学的胜利：</b>当年天文学家发现天王星轨道略微偏离牛顿定律，勒维耶用纯力学方程推算出未知行星位置，望远镜一指误差不到 1 度！'
  }},
  oort: {{
    name:'日球层与奥尔特云', type:'太阳系引力外边界', sTarget:5.40,
    desc:'太阳风在约 120 AU 处与星际介质抗衡形成日球层顶；更外围 2,000~100,000 AU（约 1.5 光年）处，是包裹整个太阳系的球形冰雪彗星壳——奥尔特云。',
    kv:[['旅行者1号','约 165 AU (~247亿km)'],['奥尔特云半径','~1.0 ~ 1.5 光年'],['长周期彗星','哈雷/海尔-波普起源地'],['到最近恒星','4.24 光年 (比邻星)']],
    aha:'<b>💡 宇宙有多空旷：</b>若把太阳缩成柚子，地球是 15 米外的针尖，而最近的恒星比邻星在 4,000 公里外——恒星之间几乎是极致的真空！'
  }},
  gaia: {{
    name:'ESA Gaia DR3 真实太阳邻域', type:'3,500 颗真实测距恒星', sTarget:6.55,
    desc:'直接源自欧空局 Gaia 空间望远镜真实天体测量数据（距太阳 ≤ 163 光年）。每颗星的 XYZ 光年坐标由真实赤经、赤纬与视差三角换算，颜色由真实 BP-RP 光谱色指数还原。',
    kv:[['真实恒星数','{star_count} 颗 (零编造)'],['覆盖半径','50 秒差距 (~163 光年)'],['最近邻居','半人马座α / 比邻星 (4.4光年)'],['夜空最亮星','天狼星 Sirius (8.6光年)']],
    aha:'<b>💡 真实三维星图：</b>平时我们在地球抬头看到的星座其实是 2D 投影假象；拖拽旋转这个真实的 3D Gaia 星图，你会发现星座瞬间“散架”还原出深邃的立体距离！'
  }},
  milkyway: {{
    name:'银河系 & 人马座 A* 黑洞', type:'棒旋星系 (SBbc)', sTarget:7.75,
    desc:'我们的母星系，直径约 10 万光年，包含 2,000~4,000 亿颗恒星。太阳位于猎户座次级旋臂内侧，距银心 2.6 万光年，以每秒 230 公里绕银心旋转，转完一圈约需 2.3 亿年（一个银河年）。',
    kv:[['星系直径','约 100,000 光年'],['中心黑洞','人马座 A* (430万太阳质量)'],['太阳距银心','26,000 光年'],['绕银心一圈','2.3 亿年 (上次恐龙刚诞生)']],
    aha:'<b>💡 时间维度震撼：</b>上一次太阳系转到今天这个银河位置时，地球上正处于三叠纪——恐龙才刚刚登上历史舞台！'
  }},
  andromeda: {{
    name:'本星系群 & 仙女座 M31', type:'直径 1,000 万光年星系家族', sTarget:8.65,
    desc:'包含银河系、仙女座大星系（M31，直径 22 万光年、约 1 万亿颗恒星）、三角座星系（M33）以及 50 多个矮星系（含大小麦哲伦云）。',
    kv:[['距仙女座 M31','254 万光年'],['肉眼极限','人类裸眼最远天体'],['相对速度','每秒靠近 110 km'],['预计大合并','约 45 亿年后']],
    aha:'<b>💡 碰撞却不撞星：</b>45 亿年后两大星系迎面相撞时，因为恒星间距实在太宽，几乎不会有两颗恒星直接相撞，但地球夜空将出现横贯天际的璀璨星河！'
  }},
  laniakea: {{
    name:'拉尼亚凯亚超星系团', type:'5.2 亿光年宇宙引力流域', sTarget:9.35,
    desc:'2014 年天文学家通过绘制 8,000 多个星系的真实运动速度场发现的超结构，囊括约 10 万个星系，所有星系如江河归海般流向“巨引源 (Great Attractor)”。',
    kv:[['结构跨度','约 5.2 亿光年'],['包含星系','约 100,000 个'],['总质量','约 10¹⁷ 倍太阳质量'],['引力汇聚点','巨引源 / 沙普利超星系团']],
    aha:'<b>💡 宇宙级水系：</b>就像地球上山脉划分长江与黄河流域，宇宙中星系也按引力速度场划分出庞大流域，我们正漂浮在拉尼亚凯亚的边缘羽毛上。'
  }},
  universe: {{
    name:'可观测宇宙 (Observable Universe)', type:'直径 930 亿光年大尺度纤维网', sTarget:9.92,
    desc:'由于宇宙大爆炸后持续膨胀（且近几十亿年加速膨胀），138 亿年前发出的光如今对应的共动距离半径达 465 亿光年（直径 930 亿光年），内含约 2 万亿个星系组成的暗物质纤维网。',
    kv:[['可观测直径','约 930 亿光年'],['宇宙年龄','137.9 亿年'],['星系总数','约 2 万亿 (2×10¹²) 个'],['能量构成','68%暗能量·27%暗物质·5%普通物质']],
    aha:'<b>💡 为什么138亿年宇宙直径有930亿光年？</b>不是光速超标，而是光子飞行途中，它脚下的三维空间本身一直在像烤葡萄干面包一样均匀膨胀拉伸！'
  }}
}};

// ======================== 行星轨道参数（科学相对顺序 + 可视化舒适比例） ========================
const PLANETS = [
  {{ key:'mercury', name:'水星', rAU:0.39, visR:0.55, sz:4.2, speed:4.15, col:'#b5a99a', col2:'#7e7468', inc:0.12, phase:0.4 }},
  {{ key:'venus',   name:'金星', rAU:0.72, visR:0.86, sz:6.5, speed:1.62, col:'#e8c987', col2:'#c49347', inc:0.06, phase:1.9 }},
  {{ key:'earth',   name:'地球', rAU:1.00, visR:1.22, sz:7.0, speed:1.00, col:'#3898ff', col2:'#2ecc71', inc:0.00, phase:3.1, hasMoon:true }},
  {{ key:'mars',    name:'火星', rAU:1.52, visR:1.65, sz:5.3, speed:0.53, col:'#e06b42', col2:'#9e3b20', inc:0.03, phase:4.6 }},
  {{ key:'jupiter', name:'木星', rAU:5.20, visR:2.75, sz:16.5,speed:0.084,col:'#dfb589', col2:'#b87143', inc:0.02, phase:0.9, banded:true, moons:4 }},
  {{ key:'saturn',  name:'土星', rAU:9.58, visR:3.95, sz:13.8,speed:0.034,col:'#ecd39e', col2:'#bda068', inc:0.04, phase:2.5, rings:true }},
  {{ key:'uranus',  name:'天王星',rAU:19.2, visR:5.15, sz:9.2, speed:0.012,col:'#8be4f0', col2:'#58b5c8', inc:0.01, phase:4.0, urRing:true }},
  {{ key:'neptune', name:'海王星',rAU:30.1, visR:6.35, sz:8.9, speed:0.006,col:'#4876ff', col2:'#2548b8', inc:0.03, phase:5.3 }}
];

// ======================== 程序化宇宙粒子生成（确定性随机种子） ========================
let _seed = 20261225;
function rand() {{ _seed = (_seed * 1664525 + 1013904223) >>> 0; return _seed / 4294967296; }}
function randn() {{ return Math.sqrt(-2*Math.log(Math.max(1e-6, rand()))) * Math.cos(2*Math.PI*rand()); }}

// 1. 深空背景恒星 (1200)
const BG_STARS = Array.from({{length:1200}}, () => ({{
  x:(rand()-0.5)*2, y:(rand()-0.5)*2, z:rand(),
  sz:0.5+rand()*1.4, a:0.2+rand()*0.65,
  c: rand()<0.2?'#a9d1ff':(rand()<0.35?'#ffe2b8':'#ffffff')
}}));

// 2. 小行星带 & 柯伊伯带
const ASTEROIDS = Array.from({{length:520}}, () => {{
  const a = rand()*Math.PI*2, r = 2.02 + rand()*0.42;
  return {{ r, a, y:(rand()-0.5)*0.12, spd:0.18+rand()*0.12, sz:0.8+rand()*1.3 }};
}});
const KUIPER = Array.from({{length:420}}, () => {{
  const a = rand()*Math.PI*2, r = 6.9 + rand()*2.3;
  return {{ r, a, y:(rand()-0.5)*0.55, spd:0.003+rand()*0.003, sz:0.8+rand()*1.4 }};
}});
// 3. 奥尔特云球壳粒子 (480)
const OORT_PTS = Array.from({{length:480}}, () => {{
  const u = rand()*2-1, th = rand()*Math.PI*2, rr = 1.6 + rand()*1.2;
  const s = Math.sqrt(1-u*u);
  return [rr*s*Math.cos(th), rr*u, rr*s*Math.sin(th), 0.7+rand()*1.4];
}});

// 4. 银河系 4 旋臂 + 银核棒 + H-II 星云 (5200 粒子)
const MW_STARS = [];
for(let i=0; i<5200; i++) {{
  const isBulge = i < 950;
  if(isBulge) {{
    // 中心棒状核球
    const bx = randn()*0.26, bz = randn()*0.12, by = randn()*0.07;
    const ang = 0.45;
    const x = bx*Math.cos(ang) - bz*Math.sin(ang);
    const z = bx*Math.sin(ang) + bz*Math.cos(ang);
    MW_STARS.push([x, by, z, 1.0+rand()*1.6, i%4===0?'#fff7db':'#ffcf7d', 0.82]);
  }} else {{
    const arm = i % 4;
    const t = Math.pow(rand(), 0.78); // 0.05 -> 1.0
    const r = 0.16 + t * 1.15;
    const twist = 3.55;
    const baseA = arm * (Math.PI / 2) + r * twist;
    const spread = (0.14 + 0.24 * t) * randn();
    const ang = baseA + spread;
    const x = r * Math.cos(ang);
    const z = r * Math.sin(ang);
    const y = randn() * (0.035 + 0.025 * (1 - t));
    const isHII = rand() < 0.055 && t > 0.22 && t < 0.85;
    let col = '#cfe4ff';
    if(isHII) col = '#ff63b1';
    else if(r < 0.42) col = '#ffe0a3';
    else if(rand() < 0.35) col = '#7dc4ff';
    else if(rand() < 0.2) col = '#ffd29c';
    MW_STARS.push([x, y, z, isHII ? 2.4+rand()*1.6 : 0.8+rand()*1.4, col, isHII?0.78:(0.35+0.55*(1-t*0.5))]);
  }}
}}

// 5. 本星系群天体 (单位：百万光年相对坐标)
const LOCAL_GROUP = [
  {{ name:'银河系 (Milky Way · 我们在这)', x:0, y:0, z:0, sz:1.0, tilt:0.3, col:'#80d4ff', spiral:true }},
  {{ name:'仙女座大星系 (M31 · 254万光年)', x:1.55, y:0.42, z:-0.95, sz:1.55, tilt:-0.55, col:'#ffd996', spiral:true }},
  {{ name:'三角座星系 (M33 · 273万光年)', x:1.95, y:-0.18, z:-0.35, sz:0.65, tilt:0.6, col:'#9ad8ff', spiral:true }},
  {{ name:'大麦哲伦星云 (LMC · 16万光年)', x:-0.16, y:-0.14, z:0.12, sz:0.26, col:'#b9dcff' }},
  {{ name:'小麦哲伦星云 (SMC · 20万光年)', x:-0.22, y:-0.19, z:0.19, sz:0.18, col:'#b9dcff' }},
  {{ name:'NGC 6822 (巴纳德星系 · 160万光年)', x:-1.05, y:0.35, z:0.75, sz:0.24, col:'#cfe3ff' }},
  {{ name:'IC 10 星暴星系 (220万光年)', x:0.85, y:0.85, z:-0.55, sz:0.22, col:'#ff9ec8' }},
  {{ name:'M110 & M32 (仙女座伴星系)', x:1.70, y:0.55, z:-1.08, sz:0.22, col:'#ffe6b3' }}
];

// 6. 拉尼亚凯亚超星系团流线 (60 条流向巨引源的星系流)
const LANIAKEA_STREAMS = [];
const GREAT_ATTRACTOR = [0.45, -0.08, -0.18];
for(let s=0; s<52; s++) {{
  const th = rand()*Math.PI*2, ph = Math.acos(2*rand()-1);
  const rad = 0.85 + rand()*0.75;
  let px = rad*Math.sin(ph)*Math.cos(th), py = rad*Math.cos(ph)*0.55, pz = rad*Math.sin(ph)*Math.sin(th);
  const pts = [];
  for(let k=0; k<=14; k++) {{
    const u = k/14;
    const curl = Math.sin(u*Math.PI) * 0.25;
    const x = px*(1-u) + GREAT_ATTRACTOR[0]*u + curl*Math.cos(th+1.2);
    const y = py*(1-u) + GREAT_ATTRACTOR[1]*u + curl*0.4*Math.sin(ph);
    const z = pz*(1-u) + GREAT_ATTRACTOR[2]*u + curl*Math.sin(th+1.2);
    pts.push([x, y, z]);
  }}
  LANIAKEA_STREAMS.push(pts);
}}

// 7. 可观测宇宙大尺度纤维网 (节点 + 纤维边)
const WEB_NODES = [];
for(let i=0; i<110; i++) {{
  // 球体内均匀分布
  let x, y, z;
  do {{ x=rand()*2-1; y=rand()*2-1; z=rand()*2-1; }} while(x*x+y*y+z*z > 0.92);
  WEB_NODES.push([x*1.12, y*1.12, z*1.12, 1.5+rand()*3.0]);
}}
const WEB_EDGES = [];
for(let i=0; i<WEB_NODES.length; i++) {{
  for(let j=i+1; j<WEB_NODES.length; j++) {{
    const dx=WEB_NODES[i][0]-WEB_NODES[j][0], dy=WEB_NODES[i][1]-WEB_NODES[j][1], dz=WEB_NODES[i][2]-WEB_NODES[j][2];
    const d = Math.hypot(dx,dy,dz);
    if(d < 0.44) WEB_EDGES.push([i, j, 1 - d/0.44]);
  }}
}}

// ======================== 画布与交互状态 ========================
const cv = document.getElementById('cv');
const ctx = cv.getContext('2d');
let W=900, H=600, DPR=window.devicePixelRatio||1;
function resize() {{
  const st = cv.parentElement;
  W = Math.max(320, st.clientWidth); H = Math.max(320, st.clientHeight);
  cv.width = Math.round(W * DPR); cv.height = Math.round(H * DPR);
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
}}
window.addEventListener('resize', resize);

let S = 0.45, targetS = 0.45;
let yaw = 0.4, pitch = 0.32, targetYaw = 0.4, targetPitch = 0.32;
let timeSec = 0, timeSpeed = 1.0;
let showOrbits = true, showLabels = true, tourActive = false, tourDir = 1, voiceOn = false;
let selectedBody = 'earth';
let drag = false, lx = 0, ly = 0;
let clickableHits = []; // 每帧收集可点击天体屏幕坐标

function speakText(txt) {{
  if(!voiceOn || !('speechSynthesis' in window)) return;
  try {{ window.speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(txt); u.lang='zh-CN'; u.rate=1.08; window.speechSynthesis.speak(u); }} catch(_){{}}
}}

// 3D 投影核心
function proj3(x, y, z, scalePx) {{
  const cy = Math.cos(yaw), sy = Math.sin(yaw);
  const cp = Math.cos(pitch), sp = Math.sin(pitch);
  const x1 = x*cy - z*sy;
  const z1 = x*sy + z*cy;
  const y2 = y*cp - z1*sp;
  const z2 = y*sp + z1*cp;
  const cam = 5.2;
  const denom = Math.max(0.45, cam - z2);
  const f = cam / denom;
  return {{ x: W*0.5 + x1*scalePx*f, y: H*0.47 - y2*scalePx*f, z: z2, f }};
}}

// 平滑淡入淡出权重 (梯形窗函数)
function layerWeight(s, a, b, c, d) {{
  if(s <= a || s >= d) return 0;
  if(s >= b && s <= c) return 1;
  if(s < b) {{ const t = (s-a)/(b-a); return t*t*(3-2*t); }}
  const t = (d-s)/(d-c); return t*t*(3-2*t);
}}

// 绘制发光球体（行星/太阳通用）
function drawLitSphere(px, py, r, cLight, cDark, lightDirX=-0.65, lightDirY=-0.45, glow=null) {{
  if(r < 0.8) return;
  if(glow) {{
    const g0 = ctx.createRadialGradient(px, py, r*0.6, px, py, r*2.4);
    g0.addColorStop(0, glow); g0.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g0; ctx.beginPath(); ctx.arc(px, py, r*2.4, 0, Math.PI*2); ctx.fill();
  }}
  const gx = px + r*lightDirX*0.5, gy = py + r*lightDirY*0.5;
  const gr = ctx.createRadialGradient(gx, gy, r*0.12, px, py, r);
  gr.addColorStop(0, cLight);
  gr.addColorStop(0.7, cDark);
  gr.addColorStop(1, '#050811');
  ctx.fillStyle = gr;
  ctx.beginPath(); ctx.arc(px, py, r, 0, Math.PI*2); ctx.fill();
}}

// 绘制精细地球（程序化大陆、云层、蓝色大气层光晕）
function drawEarthDetailed(px, py, r, rot) {{
  if(r < 1.2) return;
  // 大气层瑞利散射蓝光
  const atm = ctx.createRadialGradient(px, py, r*0.85, px, py, r*1.38);
  atm.addColorStop(0, 'rgba(76,201,240,0.48)');
  atm.addColorStop(0.55, 'rgba(56,145,255,0.16)');
  atm.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = atm;
  ctx.beginPath(); ctx.arc(px, py, r*1.38, 0, Math.PI*2); ctx.fill();

  ctx.save();
  ctx.beginPath(); ctx.arc(px, py, r, 0, Math.PI*2); ctx.clip();

  // 深海基底
  const ocean = ctx.createRadialGradient(px - r*0.35, py - r*0.28, r*0.1, px, py, r*1.1);
  ocean.addColorStop(0, '#3aa3ff');
  ocean.addColorStop(0.6, '#1353a8');
  ocean.addColorStop(1, '#06193a');
  ctx.fillStyle = ocean;
  ctx.fillRect(px-r, py-r, r*2, r*2);

  // 程序化旋转大陆板块（亚欧、非洲、美洲、澳洲示意轮廓）
  if(r > 8) {{
    const blobs = [
      {{ lon:0.3,  lat:0.32, rx:0.42, ry:0.25, c:'#2d9e64' }},  // 欧亚
      {{ lon:0.22, lat:-0.12,rx:0.22, ry:0.28, c:'#c9a75c' }},  // 非洲/撒哈拉
      {{ lon:2.4,  lat:0.25, rx:0.26, ry:0.26, c:'#339d69' }},  // 北美
      {{ lon:2.85, lat:-0.32,rx:0.17, ry:0.24, c:'#2f8c59' }},  // 南美
      {{ lon:1.15, lat:-0.42,rx:0.16, ry:0.12, c:'#c48a52' }}   // 澳洲
    ];
    for(const b of blobs) {{
      const ang = b.lon + rot;
      const sx = Math.sin(ang);
      const cz = Math.cos(ang);
      if(cz > -0.25) {{
        const cx = px + sx * r * 0.82 * Math.cos(b.lat);
        const cy = py - Math.sin(b.lat) * r * 0.85;
        ctx.fillStyle = b.c;
        ctx.globalAlpha = Math.min(0.92, (cz + 0.35));
        ctx.beginPath();
        ctx.ellipse(cx, cy, r*b.rx*Math.max(0.25, Math.abs(cz)), r*b.ry, 0.15, 0, Math.PI*2);
        ctx.fill();
      }}
    }}
    ctx.globalAlpha = 1;
    // 极地冰盖
    ctx.fillStyle = 'rgba(235,248,255,0.85)';
    ctx.beginPath(); ctx.ellipse(px, py - r*0.92, r*0.55, r*0.16, 0, 0, Math.PI*2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(px, py + r*0.93, r*0.48, r*0.14, 0, 0, Math.PI*2); ctx.fill();

    // 轻盈云带
    ctx.strokeStyle = 'rgba(255,255,255,0.34)';
    ctx.lineWidth = Math.max(1.2, r*0.05);
    for(let k=-2; k<=2; k++) {{
      const offset = ((rot*1.3 + k*1.1) % (Math.PI*2)) - Math.PI;
      ctx.beginPath();
      ctx.arc(px + offset*r*0.22, py + k*r*0.28, r*0.42, 0.2, 1.3);
      ctx.stroke();
    }}
  }}

  // 晨昏线立体阴影（右侧背阳）
  const sh = ctx.createRadialGradient(px - r*0.42, py - r*0.32, r*0.2, px + r*0.15, py + r*0.1, r*1.15);
  sh.addColorStop(0, 'rgba(255,255,255,0.08)');
  sh.addColorStop(0.58, 'rgba(0,0,0,0)');
  sh.addColorStop(0.84, 'rgba(3,9,24,0.62)');
  sh.addColorStop(1, 'rgba(1,4,12,0.92)');
  ctx.fillStyle = sh;
  ctx.fillRect(px-r, py-r, r*2, r*2);
  ctx.restore();
}}

// 绘制太阳（带动态日冕光芒）
function drawSunDetailed(px, py, r, t) {{
  if(r < 1.2) return;
  const gOuter = ctx.createRadialGradient(px, py, r*0.5, px, py, r*3.8);
  gOuter.addColorStop(0, 'rgba(255,245,190,0.95)');
  gOuter.addColorStop(0.25, 'rgba(255,180,60,0.52)');
  gOuter.addColorStop(0.55, 'rgba(255,105,30,0.16)');
  gOuter.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = gOuter;
  ctx.beginPath(); ctx.arc(px, py, r*3.8, 0, Math.PI*2); ctx.fill();

  const core = ctx.createRadialGradient(px - r*0.2, py - r*0.2, r*0.1, px, py, r);
  core.addColorStop(0, '#ffffff');
  core.addColorStop(0.45, '#ffe885');
  core.addColorStop(0.82, '#ff982b');
  core.addColorStop(1, '#d9480f');
  ctx.fillStyle = core;
  ctx.beginPath(); ctx.arc(px, py, r, 0, Math.PI*2); ctx.fill();

  // 日珥闪耀环（近距可见）
  if(r > 22) {{
    ctx.save();
    ctx.strokeStyle = 'rgba(255,160,60,0.45)';
    ctx.lineWidth = Math.max(1.5, r*0.035);
    for(let k=0; k<5; k++) {{
      const a = k*1.25 + t*0.22;
      const sx = px + Math.cos(a)*r*0.98, sy = py + Math.sin(a)*r*0.98;
      ctx.beginPath();
      ctx.arc(sx, sy, r*0.18*(0.7+0.3*Math.sin(t*1.8+k)), a-1.1, a+1.1);
      ctx.stroke();
    }}
    ctx.restore();
  }}
}}

// 绘制土星/木星/通用行星（含土星前后半环立体遮挡）
function drawPlanetBody(p, px, py, r, t) {{
  if(r < 0.8) return;
  if(p.key === 'earth') {{ drawEarthDetailed(px, py, r, t*0.45); return; }}

  // 土星后半光环
  if(p.rings && r > 2.5) {{
    ctx.save();
    ctx.translate(px, py); ctx.rotate(-0.36);
    ctx.strokeStyle = 'rgba(225,200,152,0.58)'; ctx.lineWidth = Math.max(1.5, r*0.32);
    ctx.beginPath(); ctx.ellipse(0, 0, r*2.15, r*0.62, 0, Math.PI, Math.PI*2); ctx.stroke();
    ctx.strokeStyle = 'rgba(170,145,105,0.42)'; ctx.lineWidth = Math.max(1.0, r*0.14);
    ctx.beginPath(); ctx.ellipse(0, 0, r*1.65, r*0.47, 0, Math.PI, Math.PI*2); ctx.stroke();
    ctx.restore();
  }}

  drawLitSphere(px, py, r, p.col, p.col2, -0.55, -0.45);

  // 木星条纹与大红斑
  if(p.banded && r > 6) {{
    ctx.save();
    ctx.beginPath(); ctx.arc(px, py, r, 0, Math.PI*2); ctx.clip();
    const bands = [-0.55,-0.28,0.02,0.32,0.58];
    bands.forEach((b, idx) => {{
      ctx.fillStyle = idx%2===0 ? 'rgba(165,92,48,0.42)' : 'rgba(255,235,205,0.28)';
      ctx.fillRect(px-r, py+b*r, r*2, r*0.18);
    }});
    // 大红斑
    const grsX = px + Math.sin(t*0.7)*r*0.45;
    ctx.fillStyle = 'rgba(218,78,42,0.75)';
    ctx.beginPath(); ctx.ellipse(grsX, py+r*0.26, r*0.26, r*0.15, 0, 0, Math.PI*2); ctx.fill();
    ctx.restore();
  }}

  // 天王星竖直细环
  if(p.urRing && r > 4) {{
    ctx.save(); ctx.translate(px, py); ctx.rotate(1.38);
    ctx.strokeStyle = 'rgba(155,235,245,0.4)'; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.ellipse(0, 0, r*1.7, r*0.42, 0, 0, Math.PI*2); ctx.stroke();
    ctx.restore();
  }}

  // 土星前半光环
  if(p.rings && r > 2.5) {{
    ctx.save();
    ctx.translate(px, py); ctx.rotate(-0.36);
    ctx.strokeStyle = 'rgba(238,215,168,0.78)'; ctx.lineWidth = Math.max(1.5, r*0.32);
    ctx.beginPath(); ctx.ellipse(0, 0, r*2.15, r*0.62, 0, 0, Math.PI); ctx.stroke();
    ctx.strokeStyle = 'rgba(185,158,118,0.52)'; ctx.lineWidth = Math.max(1.0, r*0.14);
    ctx.beginPath(); ctx.ellipse(0, 0, r*1.65, r*0.47, 0, 0, Math.PI); ctx.stroke();
    ctx.restore();
  }}
}}

// 绘制 3D 轨道圆环
function drawOrbit3D(radius, inc, scalePx, color, dash=null) {{
  ctx.save();
  ctx.strokeStyle = color; ctx.lineWidth = 1;
  if(dash) ctx.setLineDash(dash);
  ctx.beginPath();
  const seg = 90;
  for(let i=0; i<=seg; i++) {{
    const a = (i/seg)*Math.PI*2;
    const x = radius*Math.cos(a), z = radius*Math.sin(a), y = Math.sin(a)*radius*Math.sin(inc);
    const p = proj3(x, y, z, scalePx);
    if(i===0) ctx.moveTo(p.x, p.y); else ctx.lineTo(p.x, p.y);
  }}
  ctx.stroke();
  ctx.restore();
}}

// ======================== 各尺度图层渲染 ========================
function renderFrame() {{
  // 平滑插值相机与尺度（未拖拽时带微幅电影感巡航自转，画面始终充满生命力）
  S += (targetS - S) * 0.11;
  if(!drag) targetYaw += tourActive ? 0.0045 : 0.0014;
  yaw += (targetYaw - yaw) * 0.12;
  pitch += (targetPitch - pitch) * 0.12;
  if(tourActive) {{
    // 在关键奇观尺度放慢巡航速度，方便仔细观赏！
    const slowZone = PORTALS.some(p => Math.abs(p.s - targetS) < 0.22);
    const step = (slowZone ? 0.0052 : 0.011) * tourDir;
    targetS = Math.max(0.45, Math.min(9.95, targetS + step));
    if(tourDir > 0 && targetS >= 9.94) {{ tourActive = false; document.getElementById('btnTour').classList.remove('active'); document.getElementById('btnTour').textContent='🚀 一键宇宙巡航 (地球→宇宙)'; }}
    if(tourDir < 0 && targetS <= 0.46) {{ tourActive = false; document.getElementById('btnRevTour').classList.remove('active'); }}
  }}
  timeSec += 0.016 * timeSpeed;
  clickableHits = [];

  // 深空背景
  const bg = ctx.createRadialGradient(W*0.5, H*0.45, 20, W*0.5, H*0.5, Math.max(W,H)*0.8);
  bg.addColorStop(0, '#0a142a'); bg.addColorStop(0.55, '#040813'); bg.addColorStop(1, '#010308');
  ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);

  // 视差背景恒星
  for(const st of BG_STARS) {{
    const sx = ((st.x - yaw*0.09*(0.4+st.z)) % 2 + 3) % 2 - 1;
    const sy = ((st.y + pitch*0.07*(0.4+st.z)) % 2 + 3) % 2 - 1;
    ctx.globalAlpha = st.a;
    ctx.fillStyle = st.c;
    ctx.fillRect((sx*0.5+0.5)*W, (sy*0.5+0.5)*H, st.sz, st.sz);
  }}
  ctx.globalAlpha = 1;

  const baseScale = Math.min(W, H) * 0.34;

  // ---------- LAYER 1: 地球与月球特写 (S: 0.0 ~ 1.55) ----------
  const wEarth = layerWeight(S, -0.5, 0.0, 0.85, 1.55);
  if(wEarth > 0.01) {{
    ctx.save(); ctx.globalAlpha = wEarth;
    const zoomF = Math.pow(3.2, 0.45 - S);
    const sc = baseScale * zoomF;
    const earthR = Math.max(2, Math.min(W*0.36, 76 * zoomF));

    // ISS 低轨 & 同步轨道 & 月球轨道
    if(showOrbits) {{
      drawOrbit3D(0.46, 0.88, sc, 'rgba(56,211,159,0.45)', [3,3]);
      drawOrbit3D(0.92, 0.04, sc, 'rgba(76,201,240,0.28)', [5,5]);
      drawOrbit3D(2.15, 0.09, sc, 'rgba(245,183,76,0.48)');
    }}

    // 月球位置
    const mAng = timeSec * 0.42 + 0.8;
    const mPos = proj3(2.15*Math.cos(mAng), 0.19*Math.sin(mAng), 2.15*Math.sin(mAng), sc);
    const ePos = proj3(0, 0, 0, sc);
    const moonR = Math.max(2.5, earthR * 0.27);

    // 深度排序：月球在地球前还是后
    const drawMoon = () => {{
      drawLitSphere(mPos.x, mPos.y, moonR * mPos.f, '#e3e6ee', '#7d8392', -0.6, -0.35);
      // 月球环形山点缀
      if(moonR > 8) {{
        ctx.fillStyle = 'rgba(55,60,72,0.35)';
        ctx.beginPath(); ctx.arc(mPos.x - moonR*0.25, mPos.y - moonR*0.12, moonR*0.18, 0, Math.PI*2); ctx.fill();
        ctx.beginPath(); ctx.arc(mPos.x + moonR*0.22, mPos.y + moonR*0.24, moonR*0.14, 0, Math.PI*2); ctx.fill();
      }}
      if(showLabels) {{
        ctx.fillStyle = '#f5b74c'; ctx.font = 'bold 12px "Microsoft YaHei"'; ctx.textAlign = 'center';
        ctx.fillText('🌙 月球 (38.4万 km)', mPos.x, mPos.y - moonR*mPos.f - 10);
      }}
      clickableHits.push({{ key:'moon', x:mPos.x, y:mPos.y, r:Math.max(18, moonR*1.4) }});
    }};
    const drawEarth = () => {{
      drawEarthDetailed(ePos.x, ePos.y, earthR, timeSec*0.35);
      // ISS 亮点
      const issA = timeSec * 1.9;
      const issP = proj3(0.46*Math.cos(issA), 0.36*Math.sin(issA), 0.46*Math.sin(issA), sc);
      if(issP.z > -0.2 || earthR < 40) {{
        ctx.fillStyle = '#38d39f'; ctx.beginPath(); ctx.arc(issP.x, issP.y, 3, 0, Math.PI*2); ctx.fill();
        if(showLabels && zoomF > 0.55) {{
          ctx.fillStyle = '#38d39f'; ctx.font = '11px "Microsoft YaHei"'; ctx.textAlign = 'left';
          ctx.fillText('🛰️ 空间站轨道 (408km)', issP.x+7, issP.y+3);
        }}
      }}
      if(showLabels) {{
        ctx.fillStyle = '#4cc9f0'; ctx.font = 'bold 13px "Microsoft YaHei"'; ctx.textAlign = 'center';
        ctx.fillText('🌍 地球 (直径 12,742 km)', ePos.x, ePos.y + earthR + 20);
      }}
      clickableHits.push({{ key:'earth', x:ePos.x, y:ePos.y, r:Math.max(24, earthR) }});
    }};

    if(mPos.z < ePos.z) {{ drawMoon(); drawEarth(); }} else {{ drawEarth(); drawMoon(); }}
    ctx.restore();
  }}

  // ---------- LAYER 2: 太阳特写 & 八大行星全太阳系 (S: 1.0 ~ 5.8) ----------
  const wSolar = layerWeight(S, 0.95, 1.45, 4.95, 5.85);
  if(wSolar > 0.01) {{
    ctx.save(); ctx.globalAlpha = wSolar;
    // 在 S=1.45 时太阳很大，在 S=2.8 内太阳系填满，在 S=4.25 八大行星全景填满
    const zoomF = Math.pow(2.35, 2.75 - S);
    const sc = baseScale * 0.56 * zoomF;
    const sunP = proj3(0, 0, 0, sc);
    const sunR = Math.max(4, Math.min(W*0.26, 22 * Math.pow(2.0, 2.2 - S)));

    // 太阳对比尺（太阳特写模式 S < 2.0）
    if(S < 2.05 && showLabels) {{
      const eCompR = Math.max(1.8, sunR / 22); // 视觉示意地球大小对比
      ctx.fillStyle = '#4cc9f0';
      ctx.beginPath(); ctx.arc(sunP.x + sunR + 36, sunP.y + sunR*0.45, eCompR, 0, Math.PI*2); ctx.fill();
      ctx.fillStyle = '#9fd8ff'; ctx.font = '11.5px "Microsoft YaHei"'; ctx.textAlign = 'left';
      ctx.fillText('← 地球真实尺寸仅太阳 1/109', sunP.x + sunR + 46, sunP.y + sunR*0.45 + 4);
    }}

    // 小行星带与柯伊伯带
    if(S > 1.9 && S < 5.3) {{
      ctx.fillStyle = 'rgba(180,175,165,0.45)';
      for(const a of ASTEROIDS) {{
        const ang = a.a + timeSec * a.spd * 0.18;
        const p = proj3(a.r*Math.cos(ang), a.y, a.r*Math.sin(ang), sc);
        if(p.x>-10 && p.x<W+10 && p.y>-10 && p.y<H+10) ctx.fillRect(p.x, p.y, a.sz, a.sz);
      }}
      if(S > 3.4) {{
        ctx.fillStyle = 'rgba(130,185,245,0.34)';
        for(const k of KUIPER) {{
          const ang = k.a + timeSec * k.spd;
          const p = proj3(k.r*Math.cos(ang), k.y, k.r*Math.sin(ang), sc);
          if(p.x>-10 && p.x<W+10 && p.y>-10 && p.y<H+10) ctx.fillRect(p.x, p.y, k.sz, k.sz);
        }}
      }}
    }}

    // 轨道线
    if(showOrbits && S > 1.65) {{
      for(const pl of PLANETS) {{
        const isSel = selectedBody === pl.key;
        drawOrbit3D(pl.visR, pl.inc, sc, isSel ? 'rgba(245,183,76,0.75)' : 'rgba(110,165,245,0.25)');
      }}
    }}

    // 收集太阳 + 八大行星做深度排序
    const drawList = [{{ z: sunP.z, draw: () => {{
      drawSunDetailed(sunP.x, sunP.y, sunR, timeSec);
      if(showLabels) {{
        ctx.fillStyle = '#ffe58f'; ctx.font = 'bold 12px "Microsoft YaHei"'; ctx.textAlign = 'center';
        ctx.fillText('☀ 太阳', sunP.x, sunP.y - sunR - 10);
      }}
      clickableHits.push({{ key:'sun', x:sunP.x, y:sunP.y, r:Math.max(16, sunR) }});
    }} }}];

    for(const pl of PLANETS) {{
      const ang = pl.phase + timeSec * pl.speed * 0.35;
      const x = pl.visR * Math.cos(ang);
      const z = pl.visR * Math.sin(ang);
      const y = Math.sin(ang) * pl.visR * Math.sin(pl.inc);
      const pp = proj3(x, y, z, sc);
      const pr = Math.max(2.2, Math.min(34, pl.sz * Math.pow(zoomF, 0.35) * pp.f));
      drawList.push({{ z: pp.z, draw: () => {{
        drawPlanetBody(pl, pp.x, pp.y, pr, timeSec);
        // 选中高亮环
        if(selectedBody === pl.key) {{
          ctx.strokeStyle = '#f5b74c'; ctx.lineWidth = 1.6;
          ctx.beginPath(); ctx.arc(pp.x, pp.y, pr + 6, 0, Math.PI*2); ctx.stroke();
        }}
        // 地球小月球 / 木星伽利略卫星
        if(pl.hasMoon && pr > 4) {{
          const ma = timeSec*2.5;
          const mx = pp.x + Math.cos(ma)*(pr+8), my = pp.y + Math.sin(ma)*(pr+4)*0.5;
          ctx.fillStyle = '#dfe5f2'; ctx.beginPath(); ctx.arc(mx, my, Math.max(1.6, pr*0.24), 0, Math.PI*2); ctx.fill();
        }}
        if(pl.moons && pr > 7) {{
          for(let m=0; m<pl.moons; m++) {{
            const ma = timeSec*(1.4 - m*0.22) + m*1.6;
            const mx = pp.x + Math.cos(ma)*(pr + 7 + m*4.5), my = pp.y + Math.sin(ma)*(pr*0.35 + m*2);
            ctx.fillStyle = '#f5deb3'; ctx.beginPath(); ctx.arc(mx, my, 1.7, 0, Math.PI*2); ctx.fill();
          }}
        }}
        if(showLabels && S > 1.75) {{
          ctx.fillStyle = selectedBody===pl.key ? '#f5b74c' : '#d8e8ff';
          ctx.font = (selectedBody===pl.key?'bold ':'') + '11.5px "Microsoft YaHei"';
          ctx.textAlign = 'center';
          ctx.fillText(pl.name, pp.x, pp.y - pr - 7);
        }}
        clickableHits.push({{ key:pl.key, x:pp.x, y:pp.y, r:Math.max(15, pr+6) }});
      }} }});
    }}

    drawList.sort((a,b) => a.z - b.z).forEach(item => item.draw());

    // 小行星带 / 柯伊伯带文字标注
    if(showLabels && S > 2.3 && S < 4.5) {{
      const abP = proj3(2.22, 0.1, 0, sc);
      ctx.fillStyle = 'rgba(200,195,180,0.8)'; ctx.font = '11px "Microsoft YaHei"'; ctx.textAlign = 'center';
      ctx.fillText('☄ 主小行星带', abP.x, abP.y);
    }}
    if(showLabels && S > 3.7 && S < 5.3) {{
      const kpP = proj3(-7.6, 0.2, 0, sc);
      ctx.fillStyle = 'rgba(130,200,255,0.85)'; ctx.font = '11px "Microsoft YaHei"'; ctx.textAlign = 'center';
      ctx.fillText('❄ 柯伊伯带 (30~50 AU)', kpP.x, kpP.y);
    }}
    ctx.restore();
  }}

  // ---------- LAYER 3: 日球层与奥尔特云 (S: 4.85 ~ 6.25) ----------
  const wOort = layerWeight(S, 4.85, 5.25, 5.70, 6.25);
  if(wOort > 0.01) {{
    ctx.save(); ctx.globalAlpha = wOort;
    const sc = baseScale * 0.82 * Math.pow(2.4, 5.4 - S);
    const cP = proj3(0,0,0,sc);
    // 日球层气泡
    const helioR = Math.max(6, sc * 0.34);
    const hg = ctx.createRadialGradient(cP.x, cP.y, 2, cP.x, cP.y, helioR);
    hg.addColorStop(0, 'rgba(255,220,120,0.75)');
    hg.addColorStop(0.5, 'rgba(76,201,240,0.22)');
    hg.addColorStop(1, 'rgba(76,201,240,0)');
    ctx.fillStyle = hg; ctx.beginPath(); ctx.arc(cP.x, cP.y, helioR, 0, Math.PI*2); ctx.fill();

    // 旅行者1号轨迹箭头
    const v1 = proj3(0.52, 0.28, 0.18, sc);
    ctx.strokeStyle = '#38d39f'; ctx.lineWidth = 1.4; ctx.setLineDash([4,3]);
    ctx.beginPath(); ctx.moveTo(cP.x, cP.y); ctx.lineTo(v1.x, v1.y); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = '#38d39f'; ctx.beginPath(); ctx.arc(v1.x, v1.y, 3.5, 0, Math.PI*2); ctx.fill();
    if(showLabels) {{
      ctx.font = '11.5px "Microsoft YaHei"'; ctx.textAlign = 'left';
      ctx.fillText('🛰️ 旅行者1号 (~165 AU · 冲出日球层)', v1.x+8, v1.y+4);
    }}

    // 奥尔特云球壳粒子
    for(const pt of OORT_PTS) {{
      const p = proj3(pt[0], pt[1], pt[2], sc);
      ctx.fillStyle = 'rgba(165,215,255,0.58)';
      ctx.fillRect(p.x, p.y, pt[3]*p.f, pt[3]*p.f);
    }}
    if(showLabels) {{
      const oLbl = proj3(0, 2.35, 0, sc);
      ctx.fillStyle = '#9dd4ff'; ctx.font = 'bold 12px "Microsoft YaHei"'; ctx.textAlign = 'center';
      ctx.fillText('☁ 奥尔特彗星云球壳 (半径约 1~1.5 光年)', oLbl.x, oLbl.y);
    }}
    ctx.restore();
  }}

  // ---------- LAYER 4: 太阳邻域 ESA Gaia DR3 3,500 颗真实恒星 (S: 5.8 ~ 7.35) ----------
  const wGaia = layerWeight(S, 5.75, 6.25, 6.85, 7.38);
  if(wGaia > 0.01) {{
    ctx.save(); ctx.globalAlpha = wGaia;
    const sc = baseScale * 1.15 * Math.pow(2.5, 6.55 - S);
    const norm = 1 / 120.0; // 120光年归一化为 1.0

    if(showOrbits) {{
      [25, 50, 100, 150].forEach(ly => {{
        drawOrbit3D(ly * norm, 0, sc, 'rgba(76,201,240,0.20)', [4,5]);
        if(showLabels) {{
          const lp = proj3(ly*norm, 0, 0, sc);
          ctx.fillStyle = 'rgba(76,201,240,0.72)'; ctx.font = '10.5px "Microsoft YaHei"'; ctx.textAlign = 'left';
          ctx.fillText(ly + ' 光年', lp.x+4, lp.y);
        }}
      }});
    }}

    // 绘制 3,500 颗真实 Gaia 恒星
    for(let i=0; i<GAIA_STARS.length; i++) {{
      const st = GAIA_STARS[i];
      const p = proj3(st[0]*norm, st[2]*norm, st[1]*norm, sc);
      if(p.x < -10 || p.x > W+10 || p.y < -10 || p.y > H+10) continue;
      const r = Math.max(0.8, st[3] * 0.52 * p.f);
      ctx.fillStyle = st[4];
      ctx.beginPath(); ctx.arc(p.x, p.y, r, 0, Math.PI*2); ctx.fill();
    }}

    // 真实近距著名恒星地标
    const lm = [
      {{ n:'☉ 太阳系 (原点)', x:0, y:0, z:0, c:'#f5b74c' }},
      {{ n:'★ 半人马座α / 比邻星 (4.4光年)', x:-1.6, y:-3.8, z:-1.4, c:'#38d39f' }},
      {{ n:'★ 天狼星 Sirius (8.6光年)', x:-1.6, y:-2.5, z:8.1, c:'#8ed4ff' }},
      {{ n:'★ 牛郎星 Altair (16.7光年)', x:7.6, y:2.6, z:-14.6, c:'#bfe6ff' }},
      {{ n:'★ 织女星 Vega (25光年)', x:2.9, y:15.6, z:-19.4, c:'#a8d8ff' }},
      {{ n:'★ 大角星 Arcturus (36.7光年)', x:-29.0, y:12.1, z:-18.5, c:'#ffb86c' }}
    ];
    for(const m of lm) {{
      const p = proj3(m.x*norm, m.y*norm, m.z*norm, sc);
      ctx.strokeStyle = m.c; ctx.lineWidth = 1.3;
      ctx.beginPath(); ctx.arc(p.x, p.y, 5.5, 0, Math.PI*2); ctx.stroke();
      if(showLabels) {{
        ctx.fillStyle = m.c; ctx.font = 'bold 11.5px "Microsoft YaHei"'; ctx.textAlign = 'left';
        ctx.fillText(m.n, p.x+8, p.y+4);
      }}
    }}
    ctx.restore();
  }}

  // ---------- LAYER 5: 银河系全景 (S: 7.0 ~ 8.45) ----------
  const wMW = layerWeight(S, 7.0, 7.45, 8.05, 8.48);
  if(wMW > 0.01) {{
    ctx.save(); ctx.globalAlpha = wMW;
    const sc = baseScale * 1.45 * Math.pow(2.55, 7.75 - S);
    const mwRot = timeSec * 0.04;
    const cr = Math.cos(mwRot), sr = Math.sin(mwRot);

    // 银心光晕
    const coreP = proj3(0, 0, 0, sc);
    const cg = ctx.createRadialGradient(coreP.x, coreP.y, 2, coreP.x, coreP.y, Math.max(25, sc*0.46));
    cg.addColorStop(0, 'rgba(255,248,215,0.95)');
    cg.addColorStop(0.28, 'rgba(255,195,110,0.48)');
    cg.addColorStop(0.65, 'rgba(130,165,255,0.12)');
    cg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = cg; ctx.beginPath(); ctx.arc(coreP.x, coreP.y, Math.max(25, sc*0.46), 0, Math.PI*2); ctx.fill();

    // 5200 银河恒星与旋臂星云
    for(let i=0; i<MW_STARS.length; i++) {{
      const s = MW_STARS[i];
      const rx = s[0]*cr - s[2]*sr, rz = s[0]*sr + s[2]*cr;
      const p = proj3(rx, s[1], rz, sc);
      if(p.x < -10 || p.x > W+10 || p.y < -10 || p.y > H+10) continue;
      ctx.globalAlpha = wMW * s[5];
      ctx.fillStyle = s[4];
      const sz = s[3] * p.f;
      ctx.fillRect(p.x - sz*0.5, p.y - sz*0.5, sz, sz);
    }}
    ctx.globalAlpha = wMW;

    // 太阳系在银河系中的真实位置 (距银心 2.6 万光年 = 半径 0.52)
    const sx0 = 0.52, sz0 = 0.14;
    const sunGalP = proj3(sx0*cr - sz0*sr, 0.02, sx0*sr + sz0*cr, sc);
    const pulse = 7 + Math.sin(timeSec*5)*3;
    ctx.strokeStyle = '#4cc9f0'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(sunGalP.x, sunGalP.y, pulse, 0, Math.PI*2); ctx.stroke();
    ctx.fillStyle = '#4cc9f0'; ctx.beginPath(); ctx.arc(sunGalP.x, sunGalP.y, 3.5, 0, Math.PI*2); ctx.fill();

    if(showLabels) {{
      ctx.fillStyle = '#4cc9f0'; ctx.font = 'bold 12px "Microsoft YaHei"'; ctx.textAlign = 'left';
      ctx.fillText('📍 太阳系在这里 (猎户臂 · 距银心 2.6万光年)', sunGalP.x + 12, sunGalP.y + 4);
      ctx.fillStyle = '#f5b74c'; ctx.textAlign = 'center';
      ctx.fillText('⚫ 银心 · 人马座 A* 超大质量黑洞 (430万太阳质量)', coreP.x, coreP.y - 24);
      if(showOrbits) {{
        drawOrbit3D(1.0, 0, sc, 'rgba(176,132,255,0.25)', [6,6]);
        const edgeP = proj3(-1.05, 0, 0, sc);
        ctx.fillStyle = '#c2a6ff'; ctx.font = '11px "Microsoft YaHei"';
        ctx.fillText('↔ 银河系盘面直径约 100,000 光年', edgeP.x, edgeP.y + 18);
      }}
    }}
    clickableHits.push({{ key:'milkyway', x:coreP.x, y:coreP.y, r:30 }});
    ctx.restore();
  }}

  // ---------- LAYER 6: 本星系群 (S: 8.15 ~ 9.15) ----------
  const wLG = layerWeight(S, 8.12, 8.45, 8.85, 9.18);
  if(wLG > 0.01) {{
    ctx.save(); ctx.globalAlpha = wLG;
    const sc = baseScale * 1.05 * Math.pow(2.4, 8.65 - S);
    const mwP = proj3(0,0,0,sc);
    const m31P = proj3(LOCAL_GROUP[1].x, LOCAL_GROUP[1].y, LOCAL_GROUP[1].z, sc);

    // 银河系 <-> 仙女座 M31 碰撞引力连线
    ctx.strokeStyle = 'rgba(245,183,76,0.5)'; ctx.lineWidth = 1.5; ctx.setLineDash([5,5]);
    ctx.beginPath(); ctx.moveTo(mwP.x, mwP.y); ctx.lineTo(m31P.x, m31P.y); ctx.stroke();
    ctx.setLineDash([]);
    if(showLabels) {{
      ctx.fillStyle = '#f5b74c'; ctx.font = '11px "Microsoft YaHei"'; ctx.textAlign = 'center';
      ctx.fillText('← 254万光年 · 正以 110km/s 相互靠近 →', (mwP.x+m31P.x)*0.5, (mwP.y+m31P.y)*0.5 - 8);
    }}

    for(const g of LOCAL_GROUP) {{
      const p = proj3(g.x, g.y, g.z, sc);
      const rad = Math.max(5, g.sz * 24 * p.f);
      ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(g.tilt || 0);
      const gr = ctx.createRadialGradient(0, 0, 1, 0, 0, rad);
      gr.addColorStop(0, '#ffffff');
      gr.addColorStop(0.35, g.col);
      gr.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = gr;
      ctx.beginPath(); ctx.ellipse(0, 0, rad*1.5, rad*0.58, 0, 0, Math.PI*2); ctx.fill();
      ctx.restore();
      if(showLabels) {{
        ctx.fillStyle = g.col; ctx.font = (g.spiral?'bold ':'')+'11.5px "Microsoft YaHei"'; ctx.textAlign = 'center';
        ctx.fillText(g.name, p.x, p.y - rad*0.75 - 6);
      }}
    }}
    clickableHits.push({{ key:'andromeda', x:m31P.x, y:m31P.y, r:36 }});
    ctx.restore();
  }}

  // ---------- LAYER 7: 拉尼亚凯亚超星系团 (S: 8.9 ~ 9.65) ----------
  const wLan = layerWeight(S, 8.90, 9.18, 9.45, 9.72);
  if(wLan > 0.01) {{
    ctx.save(); ctx.globalAlpha = wLan;
    const sc = baseScale * 1.15 * Math.pow(2.5, 9.35 - S);
    for(let idx=0; idx<LANIAKEA_STREAMS.length; idx++) {{
      const st = LANIAKEA_STREAMS[idx];
      ctx.strokeStyle = idx%3===0 ? 'rgba(76,201,240,0.45)' : 'rgba(176,132,255,0.36)';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      st.forEach((pt, k) => {{
        const p = proj3(pt[0], pt[1], pt[2], sc);
        if(k===0) ctx.moveTo(p.x, p.y); else ctx.lineTo(p.x, p.y);
      }});
      ctx.stroke();
      // 星系光点沿流线移动
      const moveIdx = Math.floor((timeSec*3 + idx*1.7) % st.length);
      const mp = proj3(st[moveIdx][0], st[moveIdx][1], st[moveIdx][2], sc);
      ctx.fillStyle = '#fff'; ctx.fillRect(mp.x-1, mp.y-1, 2.2, 2.2);
    }}
    const gaP = proj3(GREAT_ATTRACTOR[0], GREAT_ATTRACTOR[1], GREAT_ATTRACTOR[2], sc);
    const gg = ctx.createRadialGradient(gaP.x, gaP.y, 2, gaP.x, gaP.y, 44);
    gg.addColorStop(0, 'rgba(245,183,76,0.95)'); gg.addColorStop(1, 'rgba(245,183,76,0)');
    ctx.fillStyle = gg; ctx.beginPath(); ctx.arc(gaP.x, gaP.y, 44, 0, Math.PI*2); ctx.fill();
    const mwDot = proj3(-0.32, 0.14, 0.25, sc);
    ctx.fillStyle = '#4cc9f0'; ctx.beginPath(); ctx.arc(mwDot.x, mwDot.y, 4, 0, Math.PI*2); ctx.fill();
    if(showLabels) {{
      ctx.fillStyle = '#f5b74c'; ctx.font = 'bold 12px "Microsoft YaHei"'; ctx.textAlign = 'center';
      ctx.fillText('🌀 巨引源 (Great Attractor · 引力汇聚核心)', gaP.x, gaP.y - 20);
      ctx.fillStyle = '#4cc9f0'; ctx.fillText('📍 银河系与本星系群 (流域边缘)', mwDot.x, mwDot.y - 12);
    }}
    ctx.restore();
  }}

  // ---------- LAYER 8: 可观测宇宙 930 亿光年大尺度纤维网 & CMB (S: 9.45 ~ 10.0) ----------
  const wUni = layerWeight(S, 9.45, 9.72, 10.5, 11.0);
  if(wUni > 0.01) {{
    ctx.save(); ctx.globalAlpha = wUni;
    const sc = baseScale * 1.12 * Math.pow(2.0, 9.92 - S);
    const cP = proj3(0,0,0,sc);
    const cmbR = sc * 1.18;

    // 宇宙微波背景辐射 (CMB) 视界球壳
    const cmbGrad = ctx.createRadialGradient(cP.x, cP.y, cmbR*0.72, cP.x, cP.y, cmbR*1.08);
    cmbGrad.addColorStop(0, 'rgba(76,201,240,0.03)');
    cmbGrad.addColorStop(0.75, 'rgba(176,132,255,0.12)');
    cmbGrad.addColorStop(0.94, 'rgba(245,183,76,0.34)');
    cmbGrad.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = cmbGrad; ctx.beginPath(); ctx.arc(cP.x, cP.y, cmbR*1.08, 0, Math.PI*2); ctx.fill();
    ctx.strokeStyle = 'rgba(245,183,76,0.48)'; ctx.lineWidth = 1.6; ctx.setLineDash([7,5]);
    ctx.beginPath(); ctx.arc(cP.x, cP.y, cmbR, 0, Math.PI*2); ctx.stroke();
    ctx.setLineDash([]);

    // 投影所有宇宙网节点
    const pNodes = WEB_NODES.map(n => proj3(n[0], n[1], n[2], sc));
    // 纤维丝
    for(const e of WEB_EDGES) {{
      const a = pNodes[e[0]], b = pNodes[e[1]];
      ctx.strokeStyle = `rgba(140,180,255,${{(0.12 + e[2]*0.42).toFixed(2)}})`;
      ctx.lineWidth = 0.7 + e[2]*1.3;
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }}
    // 超星系团发光节点
    for(let i=0; i<pNodes.length; i++) {{
      const p = pNodes[i], r = WEB_NODES[i][3] * p.f;
      const g = ctx.createRadialGradient(p.x, p.y, 0.5, p.x, p.y, r*3.2);
      g.addColorStop(0, '#fff4d4'); g.addColorStop(0.4, 'rgba(176,132,255,0.65)'); g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(p.x, p.y, r*3.2, 0, Math.PI*2); ctx.fill();
    }}
    // 中心“我们所在的拉尼亚凯亚”
    ctx.fillStyle = '#4cc9f0'; ctx.beginPath(); ctx.arc(cP.x, cP.y, 4.5, 0, Math.PI*2); ctx.fill();
    if(showLabels) {{
      ctx.fillStyle = '#4cc9f0'; ctx.font = 'bold 12px "Microsoft YaHei"'; ctx.textAlign = 'center';
      ctx.fillText('📍 地球 / 银河系 / 拉尼亚凯亚 (可观测视界中心)', cP.x, cP.y - 14);
      ctx.fillStyle = '#f5b74c'; ctx.font = 'bold 12.5px "Microsoft YaHei"';
      const cmbY = Math.max(96, cP.y - cmbR - 10);
      ctx.fillText('🌐 可观测宇宙边界 · 直径 930 亿光年 (CMB 微波背景视界)', cP.x, cmbY);
    }}
    ctx.restore();
  }}

  updateHUD();
  requestAnimationFrame(renderFrame);
}}

// ======================== HUD 与百科同步 ========================
let lastActivePortal = -1;
// 分段物理尺度精确校准锚点：[S 坐标, 画面等效真实跨度 log10(米)]
const SCALE_ANCHORS = [
  [0.00, 7.60],   // 4万 km (近地轨道特写)
  [0.45, 8.90],   // 80万 km (地球与月球系统 · 38.4万km半径)
  [1.45, 9.48],   // 300万 km (太阳直径 139万km 与日冕)
  [2.75, 11.78],  // ~4 AU (内太阳系 水/金/地/火+小行星带)
  [4.25, 13.13],  // ~90 AU (外太阳系 木/土/天/海王星+柯伊伯带)
  [5.40, 16.38],  // ~2.5 光年 (日球层与奥尔特云)
  [6.55, 18.45],  // ~300 光年 (ESA Gaia DR3 真实太阳邻域)
  [7.75, 21.05],  // ~12万 光年 (银河系全景)
  [8.65, 22.98],  // ~1,000万 光年 (本星系群 银河×仙女座)
  [9.35, 24.69],  // ~5.2亿 光年 (拉尼亚凯亚超星系团)
  [9.92, 26.94],  // ~930亿 光年 (可观测宇宙纤维网与CMB)
  [10.0, 27.00]
];
function sToLogMeters(s) {{
  if(s <= SCALE_ANCHORS[0][0]) return SCALE_ANCHORS[0][1];
  for(let i=0; i<SCALE_ANCHORS.length-1; i++) {{
    const [s0, l0] = SCALE_ANCHORS[i], [s1, l1] = SCALE_ANCHORS[i+1];
    if(s <= s1) return l0 + ((s - s0)/(s1 - s0))*(l1 - l0);
  }}
  return SCALE_ANCHORS[SCALE_ANCHORS.length-1][1];
}}
function formatPhysicalSpan(s) {{
  const logM = sToLogMeters(s);
  const meters = Math.pow(10, logM);
  const km = meters / 1e3;
  const AU = meters / 1.496e11;
  const ly = meters / 9.461e15;
  let spanText = '';
  if(km < 1e7) spanText = `约 ${{Math.round(km/10000).toLocaleString()}} 万公里`;
  else if(AU < 5000) spanText = `约 ${{AU < 10 ? AU.toFixed(1) : Math.round(AU).toLocaleString()}} 天文单位 (AU)`;
  else if(ly < 1e4) spanText = `约 ${{ly < 10 ? ly.toFixed(1) : Math.round(ly).toLocaleString()}} 光年`;
  else if(ly < 1e8) spanText = `约 ${{(ly/1e4).toFixed(1)}} 万光年`;
  else spanText = `约 ${{(ly/1e8).toFixed(1)}} 亿光年`;

  const lightSec = meters / 2.998e8;
  let ltText = '';
  if(lightSec < 60) ltText = `${{lightSec.toFixed(1)}} 秒`;
  else if(lightSec < 3600) ltText = `${{(lightSec/60).toFixed(1)}} 分钟`;
  else if(lightSec < 86400) ltText = `${{(lightSec/3600).toFixed(1)}} 小时`;
  else if(lightSec < 86400*365) ltText = `${{(lightSec/86400).toFixed(1)}} 天`;
  else if(ly < 1e4) ltText = `${{Math.round(ly).toLocaleString()}} 年`;
  else if(ly < 1e8) ltText = `${{(ly/1e4).toFixed(1)}} 万年`;
  else ltText = `${{(ly/1e8).toFixed(1)}} 亿年`;

  return {{ spanText, meta: `数量级：10^${{logM.toFixed(1)}} 米 · 光穿越画面需 ${{ltText}}` }};
}}

function updateHUD() {{
  document.getElementById('scaleSlider').value = S.toFixed(3);
  document.getElementById('hudBar').style.width = (S * 10).toFixed(1) + '%';
  const info = formatPhysicalSpan(S);
  document.getElementById('hudSpan').textContent = '当前跨度：' + info.spanText;
  document.getElementById('hudMeta').textContent = info.meta;

  // 找最近的尺度站
  let bestIdx = 0, bestDist = 999;
  PORTALS.forEach((p, idx) => {{ const d = Math.abs(p.s - S); if(d < bestDist) {{ bestDist = d; bestIdx = idx; }} }});
  if(bestIdx !== lastActivePortal) {{
    lastActivePortal = bestIdx;
    const p = PORTALS[bestIdx];
    document.getElementById('hudRealm').textContent = p.name;
    document.getElementById('scaleGuide').textContent = p.guide;
    const capEl = document.getElementById('tourCaption');
    if(capEl) capEl.textContent = `🎬 ${{p.name}}（${{p.sub}}）：${{p.guide}}`;
    if(tourActive) speakText(p.name + '。' + p.guide);
    document.querySelectorAll('.portal-btn').forEach((el, idx) => el.classList.toggle('active', idx === bestIdx));
    // 自动切到该尺度对应默认百科（除非用户刚点过具体行星且仍在太阳系范围内）
    if(!(S > 1.8 && S < 5.0 && ['mercury','venus','earth','mars','jupiter','saturn','uranus','neptune'].includes(selectedBody))) {{
      selectBody(p.body, false);
    }}
  }}
}}

function selectBody(key, jump=false) {{
  const b = BODIES[key]; if(!b) return;
  selectedBody = key;
  document.getElementById('infoName').textContent = b.name;
  document.getElementById('infoType').textContent = b.type;
  document.getElementById('infoDesc').textContent = b.desc;
  document.getElementById('infoGrid').innerHTML = b.kv.map(([k,v]) =>
    `<div class="kv"><div class="kv-k">${{k}}</div><div class="kv-v">${{v}}</div></div>`
  ).join('');
  document.getElementById('infoAha').innerHTML = b.aha;
  document.querySelectorAll('.chip').forEach(el => el.classList.toggle('selected', el.dataset.key === key));
  if(jump && b.sTarget !== undefined) {{
    tourActive = false; document.getElementById('btnTour').classList.remove('active');
    targetS = b.sTarget;
  }}
}}

function jumpPortal(idx) {{
  const p = PORTALS[idx]; if(!p) return;
  tourActive = false; document.getElementById('btnTour').classList.remove('active');
  targetS = p.s; targetPitch = p.pitch; targetYaw = p.yaw;
  selectBody(p.body, false);
}}

// ======================== 初始化 UI 组件 ========================
const portalList = document.getElementById('portalList');
PORTALS.forEach((p, idx) => {{
  const btn = document.createElement('button');
  btn.className = 'portal-btn' + (idx===0?' active':'');
  btn.innerHTML = `<div class="portal-top"><span>${{p.name}}</span>${{p.real?'<span class="tag-real">真实数据</span>':''}}</div><div class="portal-sub">${{p.sub}}</div>`;
  btn.onclick = () => jumpPortal(idx);
  portalList.appendChild(btn);
}});

const chipOrder = ['earth','moon','sun','mercury','venus','mars','jupiter','saturn','uranus','neptune','milkyway','andromeda'];
const chipNames = {{ earth:'地球',moon:'月球',sun:'太阳',mercury:'水星',venus:'金星',mars:'火星',jupiter:'木星',saturn:'土星',uranus:'天王星',neptune:'海王星',milkyway:'银河系',andromeda:'仙女座M31' }};
const chipWrap = document.getElementById('planetChips');
chipOrder.forEach(k => {{
  const el = document.createElement('span');
  el.className = 'chip'; el.dataset.key = k; el.textContent = chipNames[k];
  el.onclick = () => selectBody(k, true);
  chipWrap.appendChild(el);
}});

const tickWrap = document.getElementById('scaleTicks');
[ ['地球',0.45], ['太阳',1.45], ['内行星',2.75], ['外行星',4.25], ['奥尔特云',5.4], ['Gaia真星',6.55], ['银河系',7.75], ['本星系群',8.65], ['超星系团',9.35], ['宇宙网',9.92] ]
  .forEach(([label, sv]) => {{
    const sp = document.createElement('span'); sp.textContent = label;
    sp.onclick = () => {{ tourActive=false; document.getElementById('btnTour').classList.remove('active'); targetS = sv; }};
    tickWrap.appendChild(sp);
  }});

// ======================== 事件绑定 ========================
document.getElementById('scaleSlider').oninput = e => {{
  tourActive = false; document.getElementById('btnTour').classList.remove('active');
  targetS = parseFloat(e.target.value);
}};
cv.onwheel = e => {{
  e.preventDefault();
  tourActive = false; document.getElementById('btnTour').classList.remove('active');
  targetS = Math.max(0, Math.min(10, targetS + (e.deltaY > 0 ? 0.28 : -0.28)));
}};
cv.onpointerdown = e => {{ drag = true; lx = e.clientX; ly = e.clientY; }};
window.onpointerup = e => {{
  if(drag && Math.hypot(e.clientX - lx, e.clientY - ly) < 4) {{
    const rect = cv.getBoundingClientRect();
    const mx = e.clientX - rect.left, my = e.clientY - rect.top;
    for(const hit of clickableHits) {{
      if(Math.hypot(mx - hit.x, my - hit.y) <= hit.r) {{ selectBody(hit.key, false); break; }}
    }}
  }}
  drag = false;
}};
window.onpointermove = e => {{
  if(!drag) return;
  targetYaw += (e.clientX - lx) * 0.007;
  targetPitch = Math.max(-1.25, Math.min(1.42, targetPitch + (e.clientY - ly) * 0.007));
  lx = e.clientX; ly = e.clientY;
}};

document.getElementById('btnTour').onclick = function() {{
  tourDir = 1;
  tourActive = !tourActive;
  this.classList.toggle('active', tourActive);
  document.getElementById('btnRevTour').classList.remove('active');
  this.textContent = tourActive ? '⏸ 暂停宇宙巡航' : '🚀 一键宇宙巡航 (地球→宇宙)';
  if(tourActive && S > 9.4) {{ S = 0.45; targetS = 0.45; }}
}};
document.getElementById('btnRevTour').onclick = function() {{
  tourDir = -1; tourActive = true;
  this.classList.add('active');
  document.getElementById('btnTour').classList.remove('active');
  document.getElementById('btnTour').textContent = '🚀 一键宇宙巡航 (地球→宇宙)';
  if(S < 0.8) {{ S = 9.9; targetS = 9.9; }}
}};
document.getElementById('btnVoice').onclick = function() {{
  voiceOn = !voiceOn;
  this.classList.toggle('active', voiceOn);
  this.textContent = voiceOn ? '🔊 语音旁白: 开' : '🎙️ 语音旁白: 关';
  if(voiceOn) speakText(PORTALS[Math.max(0, lastActivePortal)].name + '。' + PORTALS[Math.max(0, lastActivePortal)].guide);
  else if('speechSynthesis' in window) window.speechSynthesis.cancel();
}};
document.getElementById('btnZoomIn').onclick = () => {{ tourActive=false; document.getElementById('btnTour').classList.remove('active'); targetS = Math.max(0, targetS - 0.55); }};
document.getElementById('btnZoomOut').onclick = () => {{ tourActive=false; document.getElementById('btnTour').classList.remove('active'); targetS = Math.min(10, targetS + 0.55); }};
document.getElementById('btnOrbits').onclick = function() {{ showOrbits = !showOrbits; this.classList.toggle('active', showOrbits); }};
document.getElementById('btnLabels').onclick = function() {{ showLabels = !showLabels; this.classList.toggle('active', showLabels); }};
document.getElementById('btnReset').onclick = () => jumpPortal(0);

[0, 1, 5, 20].forEach(sp => {{
  document.getElementById('spd' + sp).onclick = () => {{
    timeSpeed = sp;
    [0, 1, 5, 20].forEach(k => document.getElementById('spd' + k).classList.toggle('active', k === sp));
  }};
}});

resize();
selectBody('earth', false);
renderFrame();
</script>
</body>
</html>
"""


def main() -> None:
    stars = load_gaia_stars()
    html = build_html(stars)
    HTML_OUT.write_text(html, encoding="utf-8")
    print(f"[OK] 全尺度宇宙交互漫游已生成: {HTML_OUT} ({HTML_OUT.stat().st_size / 1024:.1f} KB, 内嵌真实 Gaia 恒星 {len(stars)} 颗)")


if __name__ == "__main__":
    main()
