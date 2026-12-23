#!/usr/bin/env python3
"""
生成本样板间本地高颜值视觉资产（零外链依赖，100% 离线/飞书可用，完美适配 GitHub Dark & Light 双模式）：
  1. assets/banner-header.png (1600×420 深空科技宽幅头图：超立方体 4D 几何星轨 + 中文/英文标题)
  2. assets/divider-top-dark.svg & divider-top-light.svg
  3. assets/divider-bottom-dark.svg & divider-bottom-light.svg
运行方式：
  uv run --python 3.12 --with pillow python render_banner.py
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"


def load_font(size: int, bold: bool = False):
    cands = [
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in cands:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def generate_banner_png() -> Path:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    W, H = 1600, 420
    img = Image.new("RGB", (W, H), (8, 14, 28))
    dr = ImageDraw.Draw(img)

    # 1. 深空渐层背景 + 精细坐标网格
    for y in range(H):
        u = y / H
        r = int(8 + 10 * math.sin(u * math.pi))
        g = int(14 + 16 * math.sin(u * math.pi))
        b = int(30 + 28 * math.sin(u * math.pi))
        dr.line([(0, y), (W, y)], fill=(r, g, b))

    for x in range(0, W, 48):
        dr.line([(x, 0), (x, H)], fill=(18, 30, 56), width=1)
    for y in range(0, H, 48):
        dr.line([(0, y), (W, y)], fill=(18, 30, 56), width=1)

    # 2. 右侧绘制精巧的 4D 超立方体透视投影线框（纯数学实时计算）
    verts = [[1 if (i & (1 << d)) else -1 for d in range(4)] for i in range(16)]
    edges = [(i, i ^ (1 << d)) for i in range(16) for d in range(4) if i < (i ^ (1 << d))]

    def rot(a, b, ang):
        c, s = math.cos(ang), math.sin(ang)
        return a * c - b * s, a * s + b * c

    cx, cy, scale = 1315.0, 212.0, 84.0
    # 背后柔和星云光晕同心圆
    for k in range(28, 0, -1):
        rad = k * 8.5
        col = (12 + int((28 - k) * 0.9), 22 + int((28 - k) * 1.9), 48 + int((28 - k) * 3.1))
        dr.ellipse([(cx - rad, cy - rad), (cx + rad, cy + rad)], outline=col, width=2)

    pts = []
    for x, y, z, w in verts:
        x, w = rot(x, w, 0.72)
        y, z = rot(y, z, 0.45)
        x, z = rot(x, z, 0.58)
        f4 = 3.2 / (3.2 - w)
        x3, y3, z3 = x * f4, y * f4, z * f4
        f3 = 4.6 / (4.6 - z3)
        pts.append((cx + x3 * f3 * scale, cy - y3 * f3 * scale, w))

    for i, j in edges:
        p1, p2 = pts[i], pts[j]
        u = max(0.0, min(1.0, (0.5 * (p1[2] + p2[2]) + 1.4) / 2.8))
        col = (int(196 * (1 - u) + 76 * u), int(92 * (1 - u) + 214 * u), int(248 * (1 - u) + 252 * u))
        dr.line([(p1[0], p1[1]), (p2[0], p2[1])], fill=col, width=2)
    for sx, sy, w in pts:
        u = max(0.0, min(1.0, (w + 1.4) / 2.8))
        col = (int(215 * (1 - u) + 120 * u), int(105 * (1 - u) + 235 * u), 255)
        dr.ellipse([(sx - 4.5, sy - 4.5), (sx + 4.5, sy + 4.5)], fill=col, outline=(255, 255, 255), width=1)

    # 3. 左侧：深空点缀星点 + 主副标题 + 架构胶囊标签
    star_coords = [
        (72, 62), (165, 42), (340, 56), (620, 38), (890, 52), (1035, 78),
        (98, 368), (440, 382), (760, 366), (1055, 344), (1140, 118), (1495, 72), (1535, 340),
    ]
    for sx, sy in star_coords:
        dr.ellipse([(sx - 2, sy - 2), (sx + 2, sy + 2)], fill=(155, 226, 255))

    # 顶部小标签胶囊
    dr.rounded_rectangle([(68, 56), (528, 92)], radius=18, fill=(18, 38, 72), outline=(76, 201, 240), width=1)
    dr.text((88, 63), "MULTI-DIMENSIONAL SPACE × OPEN-SOURCE VAULT", fill=(125, 224, 255), font=load_font(15, True))

    # 主标题与副标题
    dr.text((68, 114), "多维空间维度探索 · 宇宙与地球数字孪生宝库", fill=(255, 255, 255), font=load_font(44, True))
    dr.text((68, 178), "从 0D 点到无穷维认知体系 × 146 实测开源神库 × 9 模块离线交互 × 三大真实数据 MVP", fill=(168, 198, 238), font=load_font(22, False))

    # 底部四枚关键指标胶囊（100% 真实核验数字）
    pills = [
        ("0D → 11D → ∞D", "双层认知手册", (76, 201, 240)),
        ("146 实测核心库", "API 零编造核验", (60, 208, 112)),
        ("9 模块交互沙盒", "纯离线双击即玩", (245, 183, 76)),
        ("三端同源 SSOT", "GitHub / Obsidian / 飞书", (167, 139, 250)),
    ]
    px = 68
    for top_txt, bot_txt, accent in pills:
        pw = 232
        dr.rounded_rectangle([(px, 246), (px + pw, 336)], radius=12, fill=(14, 25, 48), outline=accent, width=2)
        dr.text((px + 18, 260), top_txt, fill=accent, font=load_font(20, True))
        dr.text((px + 18, 294), bot_txt, fill=(215, 228, 248), font=load_font(15, False))
        px += pw + 18

    # 底部细渐变装饰边线
    dr.line([(68, 376), (1055, 376)], fill=(42, 76, 128), width=2)
    dr.text((68, 384), "SSOT Single Source of Truth  |  Raw → Wiki → Daily 三层分流  |  Automated Lint & Index Sync", fill=(116, 146, 192), font=load_font(14, False))

    # 外框描边
    dr.rectangle([(0, 0), (W - 1, H - 1)], outline=(38, 66, 114), width=2)

    out_path = ASSETS_DIR / "banner-header.png"
    img.save(out_path, optimize=True)
    return out_path


def generate_dividers() -> list[Path]:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    files: list[Path] = []

    specs = [
        ("divider-top-dark.svg", "#0B1221", "#4CC9F0", "#8A63FF", "#F5B74C", True),
        ("divider-top-light.svg", "#FFFFFF", "#1D4ED8", "#6D28D9", "#D97706", True),
        ("divider-bottom-dark.svg", "#0B1221", "#8A63FF", "#4CC9F0", "#3CD070", False),
        ("divider-bottom-light.svg", "#FFFFFF", "#6D28D9", "#1D4ED8", "#059669", False),
    ]
    for name, _bg, c1, c2, dot, is_top in specs:
        y_line = 10 if is_top else 14
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 24" width="100%" height="24" role="img" aria-label="{name}">
  <defs>
    <linearGradient id="g_{name.replace('-', '_').replace('.', '_')}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{c1}" stop-opacity="0.05"/>
      <stop offset="22%" stop-color="{c1}" stop-opacity="0.92"/>
      <stop offset="50%" stop-color="{c2}" stop-opacity="1"/>
      <stop offset="78%" stop-color="{c1}" stop-opacity="0.92"/>
      <stop offset="100%" stop-color="{c1}" stop-opacity="0.05"/>
    </linearGradient>
  </defs>
  <rect x="20" y="{y_line}" width="1160" height="3" rx="1.5" fill="url(#g_{name.replace('-', '_').replace('.', '_')})"/>
  <circle cx="600" cy="{y_line + 1.5}" r="4.5" fill="{dot}"/>
  <circle cx="576" cy="{y_line + 1.5}" r="2.2" fill="{c1}"/>
  <circle cx="624" cy="{y_line + 1.5}" r="2.2" fill="{c2}"/>
</svg>
"""
        p = ASSETS_DIR / name
        p.write_text(svg, encoding="utf-8")
        files.append(p)
    return files


if __name__ == "__main__":
    p_png = generate_banner_png()
    svgs = generate_dividers()
    print(f"[OK] 宽幅头图已生成: {p_png} ({p_png.stat().st_size / 1024:.1f} KB)")
    print(f"[OK] 深浅双模式 SVG 分隔条已生成: {len(svgs)} 份")
