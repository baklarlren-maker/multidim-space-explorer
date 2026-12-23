#!/usr/bin/env python3
"""
MVP #1 附赠：标准 Manim Community 4D 超立方体旋转源码模板
如果你后续需要用 Manim 渲染更多带 LaTeX 公式形变的教学视频，可直接运行：
  uv run --python 3.12 --with manim python -m manim -pqh manim_4d_scene.py TesseractDoubleRotation
"""

from __future__ import annotations

import numpy as np
from manim import *  # noqa: F403


class TesseractDoubleRotation(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=68 * DEGREES, theta=-45 * DEGREES)
        title = Text("4D 超立方体 (Tesseract) · XW+YZ 双旋转", font_size=30).to_corner(UL)
        self.add_fixed_in_frame_mobjects(title)

        verts4d = np.array([[1 if (i & (1 << d)) else -1 for d in range(4)] for i in range(16)], dtype=float)
        edges = [(i, i ^ (1 << d)) for i in range(16) for d in range(4) if i < (i ^ (1 << d))]

        angle = ValueTracker(0.0)

        def proj_point(v4, a):
            x, y, z, w = v4
            # XW 旋转（第 4 维翻转）
            cx, sx = np.cos(a), np.sin(a)
            x, w = x * cx - w * sx, x * sx + w * cx
            # YZ 旋转
            cy, sy = np.cos(a * 0.5), np.sin(a * 0.5)
            y, z = y * cy - z * sy, y * sy + z * cy
            f = 3.0 / (3.0 - w)
            return np.array([x * f * 1.4, y * f * 1.4, z * f * 1.4])

        lines = always_redraw(
            lambda: VGroup(
                *[
                    Line3D(proj_point(verts4d[i], angle.get_value()), proj_point(verts4d[j], angle.get_value()), color=BLUE_B, thickness=0.025)
                    for i, j in edges
                ]
            )
        )
        self.add(lines)
        self.play(angle.animate.set_value(TAU), run_time=8, rate_func=linear)
