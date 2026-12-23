#!/usr/bin/env python3
"""
MVP #1：生成 1080p 高清 4D 超立方体（0D→4D 演化 + SO(4) 双旋转 + 4D 超球截面 + 正 24 胞体）MP4 动画
与 4D 超球体 3D 截面切片矩阵图 PNG。
运行方式：
  uv run --python 3.12 --with numpy --with pillow --with imageio --with imageio-ffmpeg python render_4d_video.py
"""

from __future__ import annotations

import math
from pathlib import Path

import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent
VIDEO_PATH = OUT_DIR / "4D_超立方体双旋转与截面_1080p.mp4"
SLICE_PNG = OUT_DIR / "4D_超球体切片矩阵图.png"

W, H = 1920, 1080
FPS = 30
TOTAL_SEC = 16
TOTAL_FRAMES = FPS * TOTAL_SEC


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


FONT_TITLE = load_font(44, bold=True)
FONT_SUB = load_font(26, bold=False)
FONT_MONO = load_font(24, bold=True)
FONT_SMALL = load_font(20, bold=False)


def make_tesseract() -> tuple[np.ndarray, list[tuple[int, int]]]:
    verts = np.array([[1 if (i & (1 << d)) else -1 for d in range(4)] for i in range(16)], dtype=np.float64)
    edges = []
    for i in range(16):
        for d in range(4):
            j = i ^ (1 << d)
            if i < j:
                edges.append((i, j))
    return verts, edges


def make_24cell() -> tuple[np.ndarray, list[tuple[int, int]]]:
    verts = []
    for a in range(4):
        for b in range(a + 1, 4):
            for sa in (-1.0, 1.0):
                for sb in (-1.0, 1.0):
                    v = [0.0, 0.0, 0.0, 0.0]
                    v[a], v[b] = sa, sb
                    verts.append(v)
    V = np.array(verts, dtype=np.float64)
    edges = []
    for i in range(len(V)):
        for j in range(i + 1, len(V)):
            if abs(np.sum((V[i] - V[j]) ** 2) - 2.0) < 1e-4:
                edges.append((i, j))
    return V, edges


def rot4d_matrix(xy: float, xz: float, yz: float, xw: float, yw: float, zw: float) -> np.ndarray:
    def plane_rot(i: int, j: int, a: float) -> np.ndarray:
        M = np.eye(4)
        c, s = math.cos(a), math.sin(a)
        M[i, i], M[i, j] = c, -s
        M[j, i], M[j, j] = s, c
        return M

    R = np.eye(4)
    for i, j, a in ((0, 1, xy), (0, 2, xz), (1, 2, yz), (0, 3, xw), (1, 3, yw), (2, 3, zw)):
        if abs(a) > 1e-9:
            R = plane_rot(i, j, a) @ R
    return R


def w_to_rgb(w: float) -> tuple[int, int, int]:
    u = max(0.0, min(1.0, (w + 1.5) / 3.0))
    r = int(220 * (1 - u) + 76 * u)
    g = int(75 * (1 - u) + 218 * u)
    b = int(245 * (1 - u) + 255 * u)
    return (r, g, b)


def project_4d(verts: np.ndarray, R: np.ndarray, scale: float, cx: float, cy: float) -> list[tuple[float, float, float, float]]:
    P = verts @ R.T
    out = []
    for x, y, z, w in P:
        f4 = 3.2 / (3.2 - w)
        x3, y3, z3 = x * f4, y * f4, z * f4
        f3 = 4.6 / (4.6 - z3)
        sx = cx + x3 * f3 * scale
        sy = cy - y3 * f3 * scale
        out.append((sx, sy, z3, w))
    return out


def make_bg() -> Image.Image:
    img = Image.new("RGB", (W, H), (7, 12, 24))
    dr = ImageDraw.Draw(img)
    for x in range(0, W, 60):
        dr.line([(x, 0), (x, H)], fill=(15, 25, 48), width=1)
    for y in range(0, H, 60):
        dr.line([(0, y), (W, y)], fill=(15, 25, 48), width=1)
    return img


def render_video() -> None:
    base_bg = make_bg()
    V_tess, E_tess = make_tesseract()
    V_24, E_24 = make_24cell()

    writer = imageio.get_writer(
        str(VIDEO_PATH),
        fps=FPS,
        codec="libx264",
        quality=8,
        pixelformat="yuv420p",
    )

    for f_idx in range(TOTAL_FRAMES):
        t = f_idx / FPS
        img = base_bg.copy()
        dr = ImageDraw.Draw(img)

        # 顶栏标题
        dr.rectangle([(0, 0), (W, 118)], fill=(11, 20, 40))
        dr.line([(0, 118), (W, 118)], fill=(38, 62, 108), width=2)

        if t < 5.5:
            # 阶段 1：0D → 4D 拉伸演化
            stage = min(4.0, t / 1.15)
            dim_cur = int(stage)
            frac = stage - dim_cur
            # 逐步将第 d 维坐标从 0 拉伸至 ±1
            V = V_tess.copy()
            for d in range(4):
                if d > dim_cur:
                    V[:, d] = 0.0
                elif d == dim_cur:
                    V[:, d] *= (0.5 - 0.5 * math.cos(min(1.0, frac) * math.pi))
            R = rot4d_matrix(0.35 + t * 0.25, 0.5 + t * 0.35, 0.25, t * 0.45, 0.2, 0.0)
            pts = project_4d(V, R, 255.0, W * 0.5, H * 0.54)

            title = f"第一幕：施莱夫利维度拉伸  0D → {min(4, dim_cur + 1)}D 超立方体"
            sub = "每升一维，沿垂直于此前所有轴的新方向复制平移并连接对应顶点（顶点数 = 2ⁿ）"
            dr.text((48, 22), title, fill=(255, 255, 255), font=FONT_TITLE)
            dr.text((48, 76), sub, fill=(142, 168, 212), font=FONT_SUB)

            # 绘边与顶点
            for i, j in sorted(E_tess, key=lambda e: (pts[e[0]][2] + pts[e[1]][2])):
                p1, p2 = pts[i], pts[j]
                if math.hypot(p1[0] - p2[0], p1[1] - p2[1]) < 1.5:
                    continue
                col = w_to_rgb(0.5 * (p1[3] + p2[3]))
                dr.line([(p1[0], p1[1]), (p2[0], p2[1])], fill=col, width=3)
            for sx, sy, z3, w in sorted(pts, key=lambda p: p[2]):
                col = w_to_rgb(w)
                r = 7
                dr.ellipse([(sx - r, sy - r), (sx + r, sy + r)], fill=col, outline=(255, 255, 255), width=2)

            dr.text((48, H - 64), f"当前维度进度: {stage:.2f}D  |  4D超立方体: 16顶点 · 32边 · 24正方形面 · 8立方体胞", fill=(245, 183, 76), font=FONT_MONO)

        elif t < 11.5:
            # 阶段 2：4D 双旋转（左侧超立方体 + 右侧4D超球穿越3D截面）
            u = t - 5.5
            R = rot4d_matrix(0.3 + u * 0.65, 0.45, 0.2, u * 1.15, 0.35, u * 0.65)
            pts = project_4d(V_tess, R, 225.0, W * 0.31, H * 0.56)

            dr.text((48, 22), "第二幕：SO(4) 四维双旋转  ×  4D 超球穿越 3D 空间实时截面", fill=(255, 255, 255), font=FONT_TITLE)
            dr.text((48, 76), "左：XY+ZW 同步正交双旋转（里外立方体吞吐翻转） |  右：固定 W 切片看 3D 球体凭空胀缩", fill=(142, 168, 212), font=FONT_SUB)

            # 分隔线
            dr.line([(W * 0.58, 150), (W * 0.58, H - 90)], fill=(36, 56, 98), width=2)

            for i, j in sorted(E_tess, key=lambda e: (pts[e[0]][2] + pts[e[1]][2])):
                p1, p2 = pts[i], pts[j]
                col = w_to_rgb(0.5 * (p1[3] + p2[3]))
                dr.line([(p1[0], p1[1]), (p2[0], p2[1])], fill=col, width=3)
            for sx, sy, z3, w in sorted(pts, key=lambda p: p[2]):
                r = 6
                dr.ellipse([(sx - r, sy - r), (sx + r, sy + r)], fill=w_to_rgb(w), outline=(255, 255, 255), width=1)

            # 右侧：4D 超球截面
            w_val = math.sin(u * 1.05) * 1.12
            rad_norm = math.sqrt(max(0.0, 1.0 - w_val * w_val)) if abs(w_val) < 1.0 else 0.0
            cx2, cy2, maxR = W * 0.79, H * 0.56, 220.0
            dr.ellipse([(cx2 - maxR, cy2 - maxR), (cx2 + maxR, cy2 + maxR)], outline=(60, 88, 138), width=2)
            if rad_norm > 0.01:
                rr = rad_norm * maxR
                # 多层同心渐变模拟 3D 球体光照
                for k in range(18, 0, -1):
                    frac_k = k / 18.0
                    rk = rr * frac_k
                    ox = -rr * 0.25 * (1 - frac_k)
                    oy = -rr * 0.25 * (1 - frac_k)
                    c_r = int(28 + 140 * (1 - frac_k))
                    c_g = int(42 + 198 * (1 - frac_k))
                    c_b = int(110 + 145 * (1 - frac_k))
                    dr.ellipse([(cx2 + ox - rk, cy2 + oy - rk), (cx2 + ox + rk, cy2 + oy + rk)], fill=(c_r, c_g, c_b))
                dr.ellipse([(cx2 - rr, cy2 - rr), (cx2 + rr, cy2 + rr)], outline=(145, 235, 255), width=2)
                # 经纬线
                dr.ellipse([(cx2 - rr, cy2 - rr * 0.28), (cx2 + rr, cy2 + rr * 0.28)], outline=(255, 255, 255), width=1)
                dr.ellipse([(cx2 - rr * 0.35, cy2 - rr), (cx2 + rr * 0.35, cy2 + rr)], outline=(200, 235, 255), width=1)
            else:
                dr.text((cx2 - 140, cy2 - 16), "超球位于 W 轴之外（空）", fill=(245, 183, 76), font=FONT_SUB)

            dr.text((48, H - 64), f"XW={u*1.15:.2f} rad  ZW={u*0.65:.2f} rad   |   4D超球截面 w={w_val:+.2f}  ⇒  3D截面半径 r=√(1-w²)={rad_norm:.2f}", fill=(245, 183, 76), font=FONT_MONO)

        else:
            # 阶段 3：4D 独一无二的正 24 胞体（24-cell）华丽谢幕
            u = t - 11.5
            R = rot4d_matrix(0.2 + u * 0.5, 0.3 + u * 0.4, 0.15, u * 1.1, u * 0.7, 0.2)
            pts = project_4d(V_24, R, 265.0, W * 0.5, H * 0.55)

            dr.text((48, 22), "第三幕：4D 空间独一无二的宝石 —— 正 24 胞体 (24-Cell)", fill=(255, 255, 255), font=FONT_TITLE)
            dr.text((48, 76), "24 顶点 · 96 条边 · 96 个正三角面 · 24 个正八面体胞 —— 3D 与 ≥5D 宇宙中均无对应物！", fill=(142, 168, 212), font=FONT_SUB)

            for i, j in sorted(E_24, key=lambda e: (pts[e[0]][2] + pts[e[1]][2])):
                p1, p2 = pts[i], pts[j]
                col = w_to_rgb(0.5 * (p1[3] + p2[3]))
                dr.line([(p1[0], p1[1]), (p2[0], p2[1])], fill=col, width=2)
            for sx, sy, z3, w in sorted(pts, key=lambda p: p[2]):
                r = 6
                dr.ellipse([(sx - r, sy - r), (sx + r, sy + r)], fill=w_to_rgb(w), outline=(255, 255, 255), width=1)

            dr.text((48, H - 64), "颜色编码第4维 W 坐标：亮青色 (W>0 靠近观察者) ↔ 紫红色 (W<0 远离观察者)", fill=(155, 231, 255), font=FONT_MONO)

        writer.append_data(np.asarray(img))

    writer.close()
    print(f"[OK] 1080p MP4 视频已生成: {VIDEO_PATH} ({VIDEO_PATH.stat().st_size / 1024 / 1024:.2f} MB)")


def render_4d_slice_matrix() -> None:
    """生成 4D 超球体沿 W 轴 8 个等距切片的高清对比图（方便直接查看理解 CT 切片法）"""
    gw, gh = 1600, 900
    img = Image.new("RGB", (gw, gh), (8, 13, 26))
    dr = ImageDraw.Draw(img)
    dr.text((42, 26), "4D 超球体 (x² + y² + z² + w² = 1) 沿第四维 W 轴的 8 帧 3D 截面切片矩阵", fill=(255, 255, 255), font=load_font(34, True))
    dr.text((42, 74), "如同 3D 苹果穿过 2D 纸面呈现圆环胀缩，4D 超球体穿过我们的 3D 空间即呈现如下 3D 球体的凭空出现 → 膨胀 → 消失", fill=(142, 168, 212), font=FONT_SMALL)

    w_vals = [-0.95, -0.75, -0.45, -0.15, 0.15, 0.45, 0.75, 0.95]
    cols, rows = 4, 2
    cell_w, cell_h = 370, 360
    start_x, start_y = 60, 128

    for idx, wv in enumerate(w_vals):
        c, r = idx % cols, idx // cols
        x0, y0 = start_x + c * cell_w, start_y + r * cell_h
        dr.rounded_rectangle([(x0 + 10, y0 + 10), (x0 + cell_w - 10, y0 + cell_h - 10)], radius=14, fill=(15, 24, 46), outline=(40, 62, 108), width=2)
        cx, cy = x0 + cell_w // 2, y0 + cell_h // 2 - 12
        max_r = 112
        dr.ellipse([(cx - max_r, cy - max_r), (cx + max_r, cy + max_r)], outline=(52, 74, 118), width=1)
        rn = math.sqrt(max(0.0, 1.0 - wv * wv))
        rr = rn * max_r
        col = w_to_rgb(wv * 1.4)
        for k in range(14, 0, -1):
            fk = k / 14.0
            rk = rr * fk
            ox, oy = -rr * 0.24 * (1 - fk), -rr * 0.24 * (1 - fk)
            fill_k = tuple(min(255, int(col[i] * (0.35 + 0.65 * (1 - fk)) + 45 * (1 - fk))) for i in range(3))
            dr.ellipse([(cx + ox - rk, cy + oy - rk), (cx + ox + rk, cy + oy + rk)], fill=fill_k)
        dr.ellipse([(cx - rr, cy - rr), (cx + rr, cy + rr)], outline=(220, 245, 255), width=2)
        dr.text((x0 + 30, y0 + cell_h - 62), f"W = {wv:+.2f}   |   截面半径 r = {rn:.3f}", fill=(245, 183, 76), font=FONT_SMALL)

    img.save(SLICE_PNG)
    print(f"[OK] 4D 超球切片矩阵图已生成: {SLICE_PNG}")


if __name__ == "__main__":
    render_4d_slice_matrix()
    render_video()
