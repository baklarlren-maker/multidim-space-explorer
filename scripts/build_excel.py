#!/usr/bin/env python3
"""
生成顶级 7-Sheet 深空科技风 Excel 宝典（openpyxl）
严格遵守：
- 所有 GitHub 数值字段（Stars / Forks / Watchers=subscribers_count / pushed_at / language / license / URL）
  100% 从 data/cache/repos/*.json 原始 API 缓存读取，绝不估算或编造。
- 缺失或抓取失败的仓库显式写入 `待核验(原因)`。
- 全表微软雅黑、深空藏青表头、柔和灰蓝斑马纹、细灰网格边框、Stars/Forks DataBar 色块条、
  活跃度与门槛红黄绿条件格式、真实 Excel 公式联动、2 张内嵌图表、冻结窗格与自动筛选。
"""

from __future__ import annotations

import json
import math
from datetime import date, datetime
from pathlib import Path
from typing import Any

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule, DataBarRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from curation import (
    AWESOME_REPOS,
    CORE_REPOS,
    DIRECTIONS_ORDER,
    OPEN_DATA_PORTALS,
    PIPELINES_DATA,
    PRACTICAL_FORMULAS,
    SEARCH_TIPS,
    KEYWORD_MATRIX,
    EXPLORATION_ROUTES,
)
from dimensions import DIMENSIONS_TABLE
from fetch_github import DATA_DIR, META_PATH, load_cached_repo

ROOT_DIR = Path(__file__).resolve().parent.parent
EXCEL_PATH = ROOT_DIR / "02_GitHub_宇宙地球与多维空间探索_全周期宝库全景图.xlsx"
CANDIDATES_PATH = DATA_DIR / "candidates.json"

# --- 深空科技风视觉配色 ---
FONT_NAME = "Microsoft YaHei"
COLOR_BANNER = "0F1C30"
COLOR_HEADER = "1B2A41"
COLOR_SUBHEADER = "243B5E"
COLOR_ZEBRA = "EEF2F7"
COLOR_WHITE = "FFFFFF"
COLOR_BORDER = "C9D1DC"
COLOR_KPI_BG = "E8EFF8"
COLOR_KPI_VAL = "0F2C59"
COLOR_LINK = "1155CC"
COLOR_NOTE_BG = "FFF8E7"
COLOR_NOTE_TXT = "6B4E16"

THIN_SIDE = Side(border_style="thin", color=COLOR_BORDER)
GRID_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)

FILL_BANNER = PatternFill("solid", fgColor=COLOR_BANNER)
FILL_HEADER = PatternFill("solid", fgColor=COLOR_HEADER)
FILL_SUBHEADER = PatternFill("solid", fgColor=COLOR_SUBHEADER)
FILL_ZEBRA = PatternFill("solid", fgColor=COLOR_ZEBRA)
FILL_WHITE = PatternFill("solid", fgColor=COLOR_WHITE)
FILL_KPI = PatternFill("solid", fgColor=COLOR_KPI_BG)
FILL_NOTE = PatternFill("solid", fgColor=COLOR_NOTE_BG)

FONT_BANNER = Font(name=FONT_NAME, size=14, bold=True, color="FFFFFF")
FONT_SUBHEADER = Font(name=FONT_NAME, size=11, bold=True, color="FFFFFF")
FONT_HEADER = Font(name=FONT_NAME, size=10, bold=True, color="FFFFFF")
FONT_BODY = Font(name=FONT_NAME, size=9.5, bold=False, color="1A2233")
FONT_BOLD = Font(name=FONT_NAME, size=9.5, bold=True, color="1A2233")
FONT_LINK = Font(name=FONT_NAME, size=9.5, underline="single", color=COLOR_LINK)
FONT_KPI_LABEL = Font(name=FONT_NAME, size=9.5, bold=True, color="334E68")
FONT_KPI_VAL = Font(name=FONT_NAME, size=13, bold=True, color=COLOR_KPI_VAL)
FONT_NOTE = Font(name=FONT_NAME, size=9, italic=True, color=COLOR_NOTE_TXT)


def weighted_text_len(text: str) -> float:
    w = 0.0
    for ch in text:
        if ord(ch) > 127:
            w += 1.85
        else:
            w += 1.0
    return w


def calc_row_height(row_values: list[Any], col_widths: list[float], min_h: float = 22.0, max_h: float = 220.0) -> float:
    max_lines = 1
    for val, col_w in zip(row_values, col_widths):
        if val is None:
            continue
        s = str(val)
        if s.startswith("="):
            continue
        eff_w = max(8.0, col_w - 2.5)
        lines = 0
        for para in s.split("\n"):
            w = weighted_text_len(para)
            lines += max(1, math.ceil(w / eff_w))
        if lines > max_lines:
            max_lines = lines
    return min(max_h, max(min_h, max_lines * 14.5 + 8.0))


def style_header_row(ws, row_idx: int, headers: list[str], widths: list[float], height: float = 30.0) -> None:
    ws.row_dimensions[row_idx].height = height
    for c_idx, (title, w) in enumerate(zip(headers, widths), 1):
        cell = ws.cell(row_idx, c_idx, title)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = GRID_BORDER
        ws.column_dimensions[get_column_letter(c_idx)].width = w


def parse_iso_date(s: str) -> date | str:
    if not s or len(s) < 10:
        return "待核验(无日期)"
    try:
        return datetime.strptime(s[:10], "%Y-%m-%d").date()
    except ValueError:
        return s[:10]


def load_fetch_meta() -> dict[str, Any]:
    if META_PATH.exists():
        try:
            return json.loads(META_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    now = datetime.now()
    return {
        "fetched_at_local": now.strftime("%Y-%m-%d %H:%M:%S"),
        "fetched_date": now.strftime("%Y-%m-%d"),
        "token_source": "unknown",
    }


def enrich_repo_entry(item: dict[str, Any]) -> dict[str, Any]:
    """将 curation 条目与真实 API 缓存合并（绝不估算数值）"""
    req_repo = item["repo"].strip()
    cached = load_cached_repo(req_repo)
    out = dict(item)
    if cached and cached.get("_ok"):
        out["real_repo"] = cached["full_name"]
        out["html_url"] = cached["html_url"]
        out["stars"] = int(cached["stargazers_count"])
        out["forks"] = int(cached["forks_count"])
        out["watchers"] = int(cached["subscribers_count"])
        out["pushed_date"] = parse_iso_date(cached.get("pushed_at", ""))
        out["language"] = cached.get("language") or "多语言/文档"
        out["license"] = cached.get("license") or "未声明"
        out["archived"] = bool(cached.get("archived", False))
        out["api_ok"] = True
    else:
        reason = (cached or {}).get("_error", "未命中缓存")
        out["real_repo"] = req_repo
        out["html_url"] = f"https://github.com/{req_repo}"
        out["stars"] = f"待核验({reason})"
        out["forks"] = f"待核验({reason})"
        out["watchers"] = f"待核验({reason})"
        out["pushed_date"] = f"待核验({reason})"
        out["language"] = "待核验"
        out["license"] = "待核验"
        out["archived"] = False
        out["api_ok"] = False
    return out


# ==============================================================================
# Sheet 00: 维度认知对照表
# ==============================================================================
def build_sheet_00(wb: openpyxl.Workbook) -> None:
    ws = wb.active
    ws.title = "00_维度认知对照表"
    ws.views.sheetView[0].showGridLines = True

    headers = [
        "序号", "维度", "维度名称", "维度分类", "所属理论/框架",
        "直觉类比（怎么一下听懂）", "脑内建模法（怎么装进脑子）",
        "核心数学/物理判据公式", "可信度分档", "实验证据现状（截至目前）",
        "对应 GitHub 开源工具", "交互演示入口",
    ]
    widths = [6, 16, 26, 16, 24, 38, 42, 38, 17, 40, 28, 24]
    style_header_row(ws, 1, headers, widths, height=32)

    for idx, d in enumerate(DIMENSIONS_TABLE, 1):
        r = idx + 1
        vals = [
            idx, d["dim"], d["name"], d["category"], d["theory"],
            d["intuition"], d["mental_model"], d["criterion"],
            d["credibility"], d["evidence"], d["tools"], d["demo"],
        ]
        fill = FILL_ZEBRA if idx % 2 == 0 else FILL_WHITE
        for c, val in enumerate(vals, 1):
            cell = ws.cell(r, c, val)
            cell.font = FONT_BOLD if c in (2, 3, 9) else FONT_BODY
            cell.fill = fill
            cell.border = GRID_BORDER
            horiz = "center" if c in (1, 2, 4, 9) else "left"
            cell.alignment = Alignment(horizontal=horiz, vertical="center", wrap_text=True)
        ws.row_dimensions[r].height = calc_row_height(vals, widths, min_h=30, max_h=120)

    last_r = len(DIMENSIONS_TABLE) + 1
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:L{last_r}"

    # 可信度三档条件格式
    ws.conditional_formatting.add(
        f"I2:I{last_r}",
        FormulaRule(
            formula=['ISNUMBER(SEARCH("已实验证实",I2))'],
            fill=PatternFill("solid", fgColor="DDF3E4"),
            font=Font(name=FONT_NAME, size=9.5, bold=True, color="14532D"),
        ),
    )
    ws.conditional_formatting.add(
        f"I2:I{last_r}",
        FormulaRule(
            formula=['ISNUMBER(SEARCH("理论假说",I2))'],
            fill=PatternFill("solid", fgColor="FEF3C7"),
            font=Font(name=FONT_NAME, size=9.5, bold=True, color="78350F"),
        ),
    )
    ws.conditional_formatting.add(
        f"I2:I{last_r}",
        FormulaRule(
            formula=['ISNUMBER(SEARCH("纯数学",I2))'],
            fill=PatternFill("solid", fgColor="E0E7FF"),
            font=Font(name=FONT_NAME, size=9.5, bold=True, color="312E81"),
        ),
    )


# ==============================================================================
# Sheet 02: GitHub核心宝库全览（先构建，供 Sheet 01 公式引用行数与 Top15 索引）
# ==============================================================================
def build_sheet_02(wb: openpyxl.Workbook) -> tuple[list[dict[str, Any]], int]:
    ws = wb.create_sheet("02_GitHub核心宝库全览")
    ws.views.sheetView[0].showGridLines = True

    # 合并真实 API 数据并按：一级方向顺序 -> Stars 降序 排列
    dir_rank = {d: i for i, d in enumerate(DIRECTIONS_ORDER)}
    enriched = [enrich_repo_entry(item) for item in CORE_REPOS]

    # 去重（按真实 full_name 小写）
    deduped: list[dict[str, Any]] = []
    seen: set[str] = set()
    for it in enriched:
        k = it["real_repo"].lower()
        if k in seen:
            continue
        seen.add(k)
        deduped.append(it)

    deduped.sort(
        key=lambda x: (
            dir_rank.get(x["direction"], 99),
            -(x["stars"] if isinstance(x["stars"], int) else -1),
        )
    )

    headers = [
        "序号",
        "所属一级方向",
        "细分二级方向",
        "仓库名称",
        "仓库链接",
        "星标数 (Stars)",
        "分支数 (Forks)",
        "真实查看数 (Watchers)",
        "最近代码更新时间",
        "活跃度评级",
        "主要语言/技术栈",
        "上手门槛",
        "库的精炼介绍",
        "能做什么",
        "核心特点",
        "好在哪里",
        "有什么不足 / 踩坑点",
        "核心目标",
        "适用场景",
        "闭环阶段链路",
        "自动化链路",
        "推荐组合工具",
        "关联扩展搜索关键词",
        "开源协议与备注",
    ]
    widths = [
        6, 28, 22, 28, 16,
        14, 13, 14, 15, 22,
        15, 10, 36, 40, 38,
        36, 38, 30, 34, 24,
        34, 30, 32, 34,
    ]
    style_header_row(ws, 1, headers, widths, height=34)

    # 隐藏辅助列 Z：基石标记
    ws.cell(1, 26, "基石标记")
    ws.column_dimensions["Z"].hidden = True

    for idx, it in enumerate(deduped, 1):
        r = idx + 1
        it["_excel_row"] = r
        is_classic = bool(it.get("classic", False))
        ws.cell(r, 26, "基石" if is_classic else "常规")

        license_note = f"协议: {it['license']}"
        if it.get("note"):
            license_note += f" | {it['note']}"
        if is_classic:
            license_note += " | [经典基石库(低频维护)]"
        if it.get("archived"):
            license_note += " | [已归档只读]"

        activity_formula = (
            f'=IF($Z{r}="基石","🏛️经典基石库(低频维护)",'
            f'IF(NOT(ISNUMBER(I{r})),"⏳待核验",'
            f'IF(I{r}>=INT(\'01_总览看板与探索路线\'!$C$8)-30,"🔥30天内极活跃",'
            f'IF(I{r}>=INT(\'01_总览看板与探索路线\'!$C$8)-180,"✅半年内活跃","⚠️超半年未更新"))))'
        )

        row_vals = [
            idx,
            it["direction"],
            it["subdirection"],
            it["real_repo"],
            "打开 GitHub ↗",
            it["stars"],
            it["forks"],
            it["watchers"],
            it["pushed_date"],
            activity_formula,
            it["language"],
            it["difficulty"],
            it["intro"],
            it["what_it_does"],
            it["features"],
            it["why_good"],
            it["pitfalls"],
            it["core_goal"],
            it["use_cases"],
            it["pipeline_stage"],
            it["automation"],
            it["combo_tools"],
            it["keywords"],
            license_note,
        ]

        fill = FILL_ZEBRA if idx % 2 == 0 else FILL_WHITE
        for c, val in enumerate(row_vals, 1):
            cell = ws.cell(r, c, val)
            cell.fill = fill
            cell.border = GRID_BORDER
            if c == 5:
                cell.hyperlink = it["html_url"]
                cell.font = FONT_LINK
                cell.alignment = Alignment(horizontal="center", vertical="center")
            elif c in (6, 7, 8):
                cell.font = FONT_BOLD if c == 6 else FONT_BODY
                cell.alignment = Alignment(horizontal="right", vertical="center")
                if isinstance(val, int):
                    cell.number_format = "#,##0"
            elif c == 9:
                cell.font = FONT_BODY
                cell.alignment = Alignment(horizontal="center", vertical="center")
                if isinstance(val, date):
                    cell.number_format = "YYYY-MM-DD"
            elif c in (1, 10, 11, 12):
                cell.font = FONT_BOLD if c in (10, 12) else FONT_BODY
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            elif c == 4:
                cell.font = FONT_BOLD
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            else:
                cell.font = FONT_BODY
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

        # 动态行高（对长文本列精准测算）
        ws.row_dimensions[r].height = calc_row_height(row_vals, widths, min_h=30, max_h=150)

    last_r = len(deduped) + 1
    ws.freeze_panes = "E2"
    ws.auto_filter.ref = f"A1:X{last_r}"

    # Stars DataBar（深海科技蓝）
    ws.conditional_formatting.add(
        f"F2:F{last_r}",
        DataBarRule(start_type="num", start_value=0, end_type="max", color="3B82F6", showValue=True),
    )
    # Forks DataBar（浅青蓝）
    ws.conditional_formatting.add(
        f"G2:G{last_r}",
        DataBarRule(start_type="num", start_value=0, end_type="max", color="67C2E8", showValue=True),
    )
    # 活跃度评级红黄绿条件格式
    ws.conditional_formatting.add(
        f"J2:J{last_r}",
        FormulaRule(
            formula=['ISNUMBER(SEARCH("极活跃",J2))'],
            fill=PatternFill("solid", fgColor="DCFCE7"),
            font=Font(name=FONT_NAME, size=9.5, bold=True, color="166534"),
        ),
    )
    ws.conditional_formatting.add(
        f"J2:J{last_r}",
        FormulaRule(
            formula=['ISNUMBER(SEARCH("半年内活跃",J2))'],
            fill=PatternFill("solid", fgColor="E0F2FE"),
            font=Font(name=FONT_NAME, size=9.5, bold=True, color="075985"),
        ),
    )
    ws.conditional_formatting.add(
        f"J2:J{last_r}",
        FormulaRule(
            formula=['ISNUMBER(SEARCH("经典基石库",J2))'],
            fill=PatternFill("solid", fgColor="FEF3C7"),
            font=Font(name=FONT_NAME, size=9.5, bold=True, color="92400E"),
        ),
    )
    ws.conditional_formatting.add(
        f"J2:J{last_r}",
        FormulaRule(
            formula=['ISNUMBER(SEARCH("超半年",J2))'],
            fill=PatternFill("solid", fgColor="FEE2E2"),
            font=Font(name=FONT_NAME, size=9.5, bold=True, color="991B1B"),
        ),
    )
    # 上手门槛颜色标签
    ws.conditional_formatting.add(
        f"L2:L{last_r}",
        CellIsRule(
            operator="equal",
            formula=['"低"'],
            fill=PatternFill("solid", fgColor="DDF3E4"),
            font=Font(name=FONT_NAME, size=9.5, bold=True, color="14532D"),
        ),
    )
    ws.conditional_formatting.add(
        f"L2:L{last_r}",
        CellIsRule(
            operator="equal",
            formula=['"中"'],
            fill=PatternFill("solid", fgColor="FEF3C7"),
            font=Font(name=FONT_NAME, size=9.5, bold=True, color="78350F"),
        ),
    )
    ws.conditional_formatting.add(
        f"L2:L{last_r}",
        CellIsRule(
            operator="equal",
            formula=['"高"'],
            fill=PatternFill("solid", fgColor="FEE2E2"),
            font=Font(name=FONT_NAME, size=9.5, bold=True, color="991B1B"),
        ),
    )

    return deduped, last_r


# ==============================================================================
# Sheet 03: Awesome导航与数据源宝库
# ==============================================================================
def build_sheet_03(wb: openpyxl.Workbook) -> tuple[list[dict[str, Any]], int]:
    ws = wb.create_sheet("03_Awesome导航与数据源宝库")
    ws.views.sheetView[0].showGridLines = True

    # Part A Banner
    ws.merge_cells("A1:K1")
    b1 = ws["A1"]
    b1.value = "一、GitHub 精选 Awesome 导航总库与官方开放数据 SDK（100% API 实时核验）"
    b1.font = FONT_BANNER
    b1.fill = FILL_BANNER
    b1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 30

    headers_a = [
        "序号", "仓库名称", "仓库链接", "覆盖领域", "星标数 (Stars)",
        "分支数 (Forks)", "真实查看数 (Watchers)", "最近更新时间",
        "主要语言", "核心内容与覆盖范围", "二次递归挖掘价值与用法",
    ]
    widths = [6, 36, 15, 24, 14, 13, 14, 14, 14, 38, 40]
    style_header_row(ws, 2, headers_a, widths, height=30)

    enriched_aw = [enrich_repo_entry(x) for x in AWESOME_REPOS]
    enriched_aw.sort(key=lambda x: -(x["stars"] if isinstance(x["stars"], int) else -1))

    for idx, it in enumerate(enriched_aw, 1):
        r = idx + 2
        vals = [
            idx, it["real_repo"], "打开 GitHub ↗", it["domain"],
            it["stars"], it["forks"], it["watchers"], it["pushed_date"],
            it["language"], it["summary"], it["mining_value"],
        ]
        fill = FILL_ZEBRA if idx % 2 == 0 else FILL_WHITE
        for c, val in enumerate(vals, 1):
            cell = ws.cell(r, c, val)
            cell.fill = fill
            cell.border = GRID_BORDER
            if c == 3:
                cell.hyperlink = it["html_url"]
                cell.font = FONT_LINK
                cell.alignment = Alignment(horizontal="center", vertical="center")
            elif c in (5, 6, 7):
                cell.font = FONT_BOLD if c == 5 else FONT_BODY
                cell.alignment = Alignment(horizontal="right", vertical="center")
                if isinstance(val, int):
                    cell.number_format = "#,##0"
            elif c == 8:
                cell.font = FONT_BODY
                cell.alignment = Alignment(horizontal="center", vertical="center")
                if isinstance(val, date):
                    cell.number_format = "YYYY-MM-DD"
            elif c in (1, 4, 9):
                cell.font = FONT_BODY
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            else:
                cell.font = FONT_BOLD if c == 2 else FONT_BODY
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws.row_dimensions[r].height = calc_row_height(vals, widths, min_h=28, max_h=110)

    aw_end_r = len(enriched_aw) + 2
    ws.conditional_formatting.add(
        f"E3:E{aw_end_r}",
        DataBarRule(start_type="num", start_value=0, end_type="max", color="3B82F6", showValue=True),
    )

    # Part B: 开放科学数据源与官方 API 门户
    start_b = aw_end_r + 2
    ws.merge_cells(f"A{start_b}:K{start_b}")
    b2 = ws.cell(start_b, 1, "二、全球顶级免费开放科学数据源、星表与官方 API 门户（零编造 · 仅收录官方入口）")
    b2.font = FONT_BANNER
    b2.fill = FILL_BANNER
    b2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[start_b].height = 30

    h_b = start_b + 1
    headers_b = [
        "序号", "数据源 / 门户名称", "官方入口链接", "所属机构", "覆盖维度/领域",
        "主要数据格式", "是否免费/需Key", "API / 协议标准", "推荐配套 Python 库",
        "核心数据资产说明", "实战应用场景",
    ]
    style_header_row(ws, h_b, headers_b, widths, height=30)

    for idx, p in enumerate(OPEN_DATA_PORTALS, 1):
        r = h_b + idx
        vals = [
            idx, p["name"], "访问官网 ↗", p["org"], p["domain"],
            p["format"], p["access"], p["protocol"], p["python_lib"],
            p["desc"], p["use_case"],
        ]
        fill = FILL_ZEBRA if idx % 2 == 0 else FILL_WHITE
        for c, val in enumerate(vals, 1):
            cell = ws.cell(r, c, val)
            cell.fill = fill
            cell.border = GRID_BORDER
            if c == 3:
                cell.hyperlink = p["url"]
                cell.font = FONT_LINK
                cell.alignment = Alignment(horizontal="center", vertical="center")
            elif c in (1, 4, 5, 6, 7):
                cell.font = FONT_BODY
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            else:
                cell.font = FONT_BOLD if c == 2 else FONT_BODY
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws.row_dimensions[r].height = calc_row_height(vals, widths, min_h=28, max_h=100)

    ws.freeze_panes = "A3"
    ws.auto_filter.ref = f"A2:K{aw_end_r}"
    return enriched_aw, aw_end_r


# ==============================================================================
# Sheet 01: 总览看板与探索路线（插在 Sheet 00 之后，索引 1）
# ==============================================================================
def build_sheet_01(
    wb: openpyxl.Workbook,
    core_repos: list[dict[str, Any]],
    core_last_r: int,
    aw_end_r: int,
    portal_count: int,
    meta: dict[str, Any],
) -> None:
    ws = wb.create_sheet("01_总览看板与探索路线", index=1)
    ws.views.sheetView[0].showGridLines = True

    # 列宽设置
    col_w = {
        1: 30, 2: 14, 3: 24, 4: 16, 5: 16, 6: 16, 7: 16,
        8: 4, 9: 28, 10: 14, 11: 14, 12: 14, 13: 14, 14: 14, 15: 14,
    }
    for c, w in col_w.items():
        ws.column_dimensions[get_column_letter(c)].width = w

    # 顶栏 Banner
    ws.merge_cells("A1:O1")
    t1 = ws["A1"]
    t1.value = "宇宙 · 地球 · 多维空间探索 —— GitHub 全周期开源宝库全景看板"
    t1.font = Font(name=FONT_NAME, size=16, bold=True, color="FFFFFF")
    t1.fill = FILL_BANNER
    t1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 38

    ws.merge_cells("A2:O2")
    n1 = ws["A2"]
    n1.value = (
        f"数据真实性声明：全部 Stars / Forks / 真实 Watchers(subscribers_count) / 最近更新时间 / 语言 / License 均由脚本通过 GitHub REST API 实时核验"
        f"（Token来源: {meta.get('token_source', 'gh_cli')}）；中文介绍、优缺点与上手门槛为基于简介与文档的编辑评估。"
    )
    n1.font = FONT_NOTE
    n1.fill = FILL_NOTE
    n1.alignment = Alignment(horizontal="left", vertical="center", indent=1, wrap_text=True)
    ws.row_dimensions[2].height = 24

    # KPI 区块（行 4~8，A~G 列）
    ws.merge_cells("A4:G4")
    k_hdr = ws["A4"]
    k_hdr.value = "核心 KPI 实时汇总（全自动 Excel 公式联动主表）"
    k_hdr.font = FONT_SUBHEADER
    k_hdr.fill = FILL_SUBHEADER
    k_hdr.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[4].height = 26

    # 抓取时间戳（C8，供 Sheet 02 活跃度公式直接引用）
    fetched_str = meta.get("fetched_at_local", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    try:
        fetched_dt = datetime.strptime(fetched_str[:19], "%Y-%m-%d %H:%M:%S")
    except ValueError:
        fetched_dt = datetime.now()

    kpi_rows = [
        ("总收录核心仓库数", f"=COUNTA('02_GitHub核心宝库全览'!D2:D{core_last_r})", "#,##0",
         "近半年活跃库数", f"=COUNTIFS('02_GitHub核心宝库全览'!J2:J{core_last_r},\"*活跃*\")", "#,##0"),
        ("覆盖一级方向数", "=COUNTA(A12:A18)", "#,##0",
         "近半年活跃库占比", "=IFERROR(F5/C5,0)", "0.0%"),
        ("经典基石库数（低频维护）", f"=COUNTIF('02_GitHub核心宝库全览'!J2:J{core_last_r},\"*经典基石库*\")", "#,##0",
         "Awesome 与数据门户总数", f"=COUNTA('03_Awesome导航与数据源宝库'!B3:B{aw_end_r})+{portal_count}", "#,##0"),
        ("数据抓取核验时间戳", fetched_dt, "YYYY-MM-DD HH:MM",
         "最高星标核心库", f"=INDEX('02_GitHub核心宝库全览'!D2:D{core_last_r},MATCH(MAX('02_GitHub核心宝库全览'!F2:F{core_last_r}),'02_GitHub核心宝库全览'!F2:F{core_last_r},0))", "@"),
    ]

    for idx, (l1, v1, f1, l2, v2, f2) in enumerate(kpi_rows):
        r = 5 + idx
        ws.row_dimensions[r].height = 25
        ws.merge_cells(f"A{r}:B{r}")
        c_l1 = ws.cell(r, 1, l1)
        c_l1.font = FONT_KPI_LABEL
        c_l1.fill = FILL_KPI
        c_l1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        c_v1 = ws.cell(r, 3, v1)
        c_v1.font = FONT_KPI_VAL if idx != 3 else Font(name=FONT_NAME, size=10.5, bold=True, color=COLOR_KPI_VAL)
        c_v1.fill = FILL_WHITE
        c_v1.alignment = Alignment(horizontal="center", vertical="center")
        c_v1.number_format = f1

        ws.merge_cells(f"D{r}:E{r}")
        c_l2 = ws.cell(r, 4, l2)
        c_l2.font = FONT_KPI_LABEL
        c_l2.fill = FILL_KPI
        c_l2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        ws.merge_cells(f"F{r}:G{r}")
        c_v2 = ws.cell(r, 6, v2)
        c_v2.font = FONT_KPI_VAL if idx != 3 else Font(name=FONT_NAME, size=10.5, bold=True, color=COLOR_KPI_VAL)
        c_v2.fill = FILL_WHITE
        c_v2.alignment = Alignment(horizontal="center", vertical="center")
        c_v2.number_format = f2

        for cc in range(1, 8):
            ws.cell(r, cc).border = GRID_BORDER

    # 按所属方向统计汇总表（行 10~19，A~G 列）
    ws.merge_cells("A10:G10")
    s_hdr = ws["A10"]
    s_hdr.value = "按「所属一级方向」动态统计汇总（COUNTIF / AVERAGEIF / MAXIFS / SUMIF）"
    s_hdr.font = FONT_SUBHEADER
    s_hdr.fill = FILL_SUBHEADER
    s_hdr.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[10].height = 26

    dir_headers = ["所属一级方向", "精选库数", "占比", "平均星标", "最高星标", "累计星标", "近半年活跃数"]
    ws.row_dimensions[11].height = 28
    for c, h in enumerate(dir_headers, 1):
        cell = ws.cell(11, c, h)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = GRID_BORDER

    for i, d_name in enumerate(DIRECTIONS_ORDER):
        r = 12 + i
        ws.row_dimensions[r].height = 24
        fill = FILL_ZEBRA if i % 2 == 1 else FILL_WHITE
        row_formulas = [
            d_name,
            f"=COUNTIF('02_GitHub核心宝库全览'!$B$2:$B${core_last_r},A{r})",
            f"=IFERROR(B{r}/$B$19,0)",
            f"=IFERROR(AVERAGEIF('02_GitHub核心宝库全览'!$B$2:$B${core_last_r},A{r},'02_GitHub核心宝库全览'!$F$2:$F${core_last_r}),0)",
            f"=IFERROR(MAXIFS('02_GitHub核心宝库全览'!$F$2:$F${core_last_r},'02_GitHub核心宝库全览'!$B$2:$B${core_last_r},A{r}),0)",
            f"=SUMIF('02_GitHub核心宝库全览'!$B$2:$B${core_last_r},A{r},'02_GitHub核心宝库全览'!$F$2:$F${core_last_r})",
            f"=COUNTIFS('02_GitHub核心宝库全览'!$B$2:$B${core_last_r},A{r},'02_GitHub核心宝库全览'!$J$2:$J${core_last_r},\"*活跃*\")",
        ]
        fmts = ["@", "#,##0", "0.0%", "#,##0", "#,##0", "#,##0", "#,##0"]
        for c, (val, fmt) in enumerate(zip(row_formulas, fmts), 1):
            cell = ws.cell(r, c, val)
            cell.font = FONT_BOLD if c == 1 and "多维空间" in d_name else FONT_BODY
            cell.fill = fill
            cell.border = GRID_BORDER
            cell.alignment = Alignment(horizontal="left" if c == 1 else "right", vertical="center")
            cell.number_format = fmt

    # 合计行 19
    ws.row_dimensions[19].height = 25
    tot_vals = [
        "合计 / 全局均值",
        "=SUM(B12:B18)",
        "=SUM(C12:C18)",
        f"=IFERROR(AVERAGE('02_GitHub核心宝库全览'!$F$2:$F${core_last_r}),0)",
        "=MAX(E12:E18)",
        "=SUM(F12:F18)",
        "=SUM(G12:G18)",
    ]
    tot_fmts = ["@", "#,##0", "0.0%", "#,##0", "#,##0", "#,##0", "#,##0"]
    for c, (val, fmt) in enumerate(zip(tot_vals, tot_fmts), 1):
        cell = ws.cell(19, c, val)
        cell.font = FONT_BOLD
        cell.fill = FILL_KPI
        cell.border = GRID_BORDER
        cell.alignment = Alignment(horizontal="left" if c == 1 else "right", vertical="center")
        cell.number_format = fmt

    # Top 15 高星仓库排行联动表（行 21~37，A~E 列，全部公式引用主表！）
    ws.merge_cells("A21:G21")
    t15_hdr = ws["A21"]
    t15_hdr.value = "Top 15 行业标杆高星仓库排行（公式直连主表 · 图表数据源）"
    t15_hdr.font = FONT_SUBHEADER
    t15_hdr.fill = FILL_SUBHEADER
    t15_hdr.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[21].height = 26

    t15_cols = ["仓库名称", "星标数 (Stars)", "所属方向", "分支数 (Forks)", "Watchers", "语言", "活跃度"]
    ws.row_dimensions[22].height = 26
    for c, h in enumerate(t15_cols, 1):
        cell = ws.cell(22, c, h)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = GRID_BORDER

    top15 = sorted(
        [x for x in core_repos if isinstance(x["stars"], int)],
        key=lambda x: x["stars"],
        reverse=True,
    )[:15]
    for i, it in enumerate(top15):
        r = 23 + i
        src_r = it["_excel_row"]
        ws.row_dimensions[r].height = 22
        fill = FILL_ZEBRA if i % 2 == 1 else FILL_WHITE
        refs = [
            f"='02_GitHub核心宝库全览'!D{src_r}",
            f"='02_GitHub核心宝库全览'!F{src_r}",
            f"='02_GitHub核心宝库全览'!B{src_r}",
            f"='02_GitHub核心宝库全览'!G{src_r}",
            f"='02_GitHub核心宝库全览'!H{src_r}",
            f"='02_GitHub核心宝库全览'!K{src_r}",
            f"='02_GitHub核心宝库全览'!J{src_r}",
        ]
        fmts = ["@", "#,##0", "@", "#,##0", "#,##0", "@", "@"]
        for c, (val, fmt) in enumerate(zip(refs, fmts), 1):
            cell = ws.cell(r, c, val)
            cell.font = FONT_BOLD if c in (1, 2) else FONT_BODY
            cell.fill = fill
            cell.border = GRID_BORDER
            cell.alignment = Alignment(horizontal="right" if c in (2, 4, 5) else "left", vertical="center")
            cell.number_format = fmt

    # 图表 1：各方向精选库数量分布（放右侧 I4:O19）
    chart1 = BarChart()
    chart1.type = "bar"
    chart1.style = 10
    chart1.title = "各一级方向精选开源库数量分布（方向4多维空间加权深挖）"
    chart1.y_axis.title = None
    chart1.x_axis.title = "收录库数"
    data_ref1 = Reference(ws, min_col=2, min_row=11, max_row=18)
    cats_ref1 = Reference(ws, min_col=1, min_row=12, max_row=18)
    chart1.add_data(data_ref1, titles_from_data=True)
    chart1.set_categories(cats_ref1)
    chart1.legend = None
    chart1.width = 19.5
    chart1.height = 10.5
    ws.add_chart(chart1, "I4")

    # 图表 2：Top 15 高星仓库排行（放右侧 I21:O37）
    chart2 = BarChart()
    chart2.type = "bar"
    chart2.style = 11
    chart2.title = "Top 15 标杆高星开源仓库排行 (Stars)"
    chart2.x_axis.title = "Stars"
    data_ref2 = Reference(ws, min_col=2, min_row=22, max_row=37)
    cats_ref2 = Reference(ws, min_col=1, min_row=23, max_row=37)
    chart2.add_data(data_ref2, titles_from_data=True)
    chart2.set_categories(cats_ref2)
    chart2.legend = None
    chart2.width = 19.5
    chart2.height = 11.5
    ws.add_chart(chart2, "I21")

    # 推荐上手组合路线（行 39 起，A~O 合并排版）
    ws.merge_cells("A39:O39")
    r_hdr = ws["A39"]
    r_hdr.value = "面向不同探索目标的 4 条黄金上手组合路线（从“看懂多维空间”到“科研/工程实战”）"
    r_hdr.font = FONT_SUBHEADER
    r_hdr.fill = FILL_SUBHEADER
    r_hdr.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[39].height = 28

    route_headers = [
        ("A40:B40", "目标场景与路线名称"),
        ("C40:D40", "适合人群 / 阶段"),
        ("E40:G40", "推荐黄金组合仓库"),
        ("H40:K40", "分步上手动作（最小闭环）"),
        ("L40:O40", "预期可见成果与硬件要求"),
    ]
    ws.row_dimensions[40].height = 26
    for rng, title in route_headers:
        ws.merge_cells(rng)
        top_left = rng.split(":")[0]
        cell = ws[top_left]
        cell.value = title
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = Alignment(horizontal="center", vertical="center")
        # 边框补齐合并区域
        start_c, end_c = rng.split(":")
        c1 = openpyxl.utils.column_index_from_string(start_c.rstrip("0123456789"))
        c2 = openpyxl.utils.column_index_from_string(end_c.rstrip("0123456789"))
        for cc in range(c1, c2 + 1):
            ws.cell(40, cc).border = GRID_BORDER

    for idx, rt in enumerate(EXPLORATION_ROUTES):
        r = 41 + idx
        fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE
        blocks = [
            (f"A{r}:B{r}", rt["name"], True),
            (f"C{r}:D{r}", rt["audience"], False),
            (f"E{r}:G{r}", rt["repos"], True),
            (f"H{r}:K{r}", rt["steps"], False),
            (f"L{r}:O{r}", rt["output"], False),
        ]
        for rng, val, is_b in blocks:
            ws.merge_cells(rng)
            top_left = rng.split(":")[0]
            cell = ws[top_left]
            cell.value = val
            cell.font = FONT_BOLD if is_b else FONT_BODY
            cell.fill = fill
            cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            start_c, end_c = rng.split(":")
            c1 = openpyxl.utils.column_index_from_string(start_c.rstrip("0123456789"))
            c2 = openpyxl.utils.column_index_from_string(end_c.rstrip("0123456789"))
            for cc in range(c1, c2 + 1):
                ws.cell(r, cc).border = GRID_BORDER
                ws.cell(r, cc).fill = fill
        ws.row_dimensions[r].height = 68

    ws.freeze_panes = "A3"


# ==============================================================================
# Sheet 04: GitHub彻底挖掘实操公式库
# ==============================================================================
def build_sheet_04(wb: openpyxl.Workbook) -> None:
    ws = wb.create_sheet("04_GitHub彻底挖掘实操公式库")
    ws.views.sheetView[0].showGridLines = True

    ws.merge_cells("A1:F1")
    b1 = ws["A1"]
    b1.value = "一、25 条可直接复制进 GitHub 搜索框 / gh search repos 的进阶挖掘公式"
    b1.font = FONT_BANNER
    b1.fill = FILL_BANNER
    b1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 30

    headers = ["序号", "所属方向", "可直接复制的 GitHub 高级检索公式", "公式语法拆解", "适用挖掘目的", "预期挖出的宝藏类型"]
    widths = [6, 26, 52, 34, 30, 34]
    style_header_row(ws, 2, headers, widths, height=30)

    for idx, f in enumerate(PRACTICAL_FORMULAS, 1):
        r = idx + 2
        vals = [idx, f["dir"], f["formula"], f["meaning"], f["purpose"], f["expected"]]
        fill = FILL_ZEBRA if idx % 2 == 0 else FILL_WHITE
        for c, val in enumerate(vals, 1):
            cell = ws.cell(r, c, val)
            cell.fill = fill
            cell.border = GRID_BORDER
            cell.font = Font(name="Consolas", size=9.5, bold=True, color="0F2C59") if c == 3 else FONT_BODY
            cell.alignment = Alignment(horizontal="center" if c == 1 else "left", vertical="center", wrap_text=True)
        ws.row_dimensions[r].height = calc_row_height(vals, widths, min_h=28, max_h=95)

    end_a = len(PRACTICAL_FORMULAS) + 2

    # Part B: 全维度扩展关键词矩阵
    start_b = end_a + 2
    ws.merge_cells(f"A{start_b}:F{start_b}")
    b2 = ws.cell(start_b, 1, "二、全维度扩展关键词矩阵（中英文核心词 × 学术专业词 × GitHub Topic 标签）")
    b2.font = FONT_BANNER
    b2.fill = FILL_BANNER
    b2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[start_b].height = 30

    hb = start_b + 1
    headers_b = ["序号", "一级方向", "中文核心检索词", "英文核心检索词", "学术 / 专业术语词", "GitHub 高频 Topic 标签"]
    style_header_row(ws, hb, headers_b, widths, height=30)

    for idx, kw in enumerate(KEYWORD_MATRIX, 1):
        r = hb + idx
        vals = [idx, kw["dir"], kw["cn"], kw["en"], kw["academic"], kw["topics"]]
        fill = FILL_ZEBRA if idx % 2 == 0 else FILL_WHITE
        for c, val in enumerate(vals, 1):
            cell = ws.cell(r, c, val)
            cell.fill = fill
            cell.border = GRID_BORDER
            cell.font = FONT_BOLD if c == 2 else FONT_BODY
            cell.alignment = Alignment(horizontal="center" if c == 1 else "left", vertical="center", wrap_text=True)
        ws.row_dimensions[r].height = calc_row_height(vals, widths, min_h=34, max_h=110)

    end_b = hb + len(KEYWORD_MATRIX)

    # Part C: 进阶挖掘技巧
    start_c = end_b + 2
    ws.merge_cells(f"A{start_c}:F{start_c}")
    b3 = ws.cell(start_c, 1, "三、把 GitHub 挖得更彻底的 6 大高阶情报挖掘技巧")
    b3.font = FONT_BANNER
    b3.fill = FILL_BANNER
    b3.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[start_c].height = 30

    hc = start_c + 1
    headers_c = ["序号", "技巧名称", "实操入口 / 命令行模板", "核心原理", "能挖到什么", "防坑提示"]
    style_header_row(ws, hc, headers_c, widths, height=30)

    for idx, tip in enumerate(SEARCH_TIPS, 1):
        r = hc + idx
        vals = [idx, tip["name"], tip["cmd"], tip["principle"], tip["gain"], tip["caveat"]]
        fill = FILL_ZEBRA if idx % 2 == 0 else FILL_WHITE
        for c, val in enumerate(vals, 1):
            cell = ws.cell(r, c, val)
            cell.fill = fill
            cell.border = GRID_BORDER
            cell.font = Font(name="Consolas", size=9.5, color="0F2C59") if c == 3 else (FONT_BOLD if c == 2 else FONT_BODY)
            cell.alignment = Alignment(horizontal="center" if c == 1 else "left", vertical="center", wrap_text=True)
        ws.row_dimensions[r].height = calc_row_height(vals, widths, min_h=32, max_h=105)

    ws.freeze_panes = "A3"
    ws.auto_filter.ref = f"A2:F{end_a}"


# ==============================================================================
# Sheet 05: 完整周期闭环与自动化提效方案
# ==============================================================================
def build_sheet_05(wb: openpyxl.Workbook) -> None:
    ws = wb.create_sheet("05_完整周期闭环与自动化提效方案")
    ws.views.sheetView[0].showGridLines = True

    ws.merge_cells("A1:I1")
    b1 = ws["A1"]
    b1.value = "五大端到端闭环工作流（End-to-End Pipelines）—— 从数据拉取到多维可视化与自动情报巡检"
    b1.font = FONT_BANNER
    b1.fill = FILL_BANNER
    b1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 32

    headers = [
        "方案编号", "闭环方案名称", "闭环阶段", "核心开源仓库组合",
        "阶段任务说明", "可直接执行的命令行 / 自动化接入点", "阶段交付产出物",
        "本机硬件适配（32G+核显）", "提效价值与复盘指标",
    ]
    widths = [11, 28, 20, 28, 34, 40, 26, 24, 28]
    style_header_row(ws, 2, headers, widths, height=30)

    r = 3
    for idx, row in enumerate(PIPELINES_DATA, 1):
        vals = [
            row["id"], row["name"], row["stage"], row["repos"],
            row["task"], row["cmd"], row["output"], row["hardware"], row["value"],
        ]
        fill = FILL_ZEBRA if idx % 2 == 0 else FILL_WHITE
        for c, val in enumerate(vals, 1):
            cell = ws.cell(r, c, val)
            cell.fill = fill
            cell.border = GRID_BORDER
            if c == 6:
                cell.font = Font(name="Consolas", size=9, color="0F2C59")
            elif c in (1, 2, 3):
                cell.font = FONT_BOLD
            else:
                cell.font = FONT_BODY
            cell.alignment = Alignment(horizontal="center" if c in (1, 3) else "left", vertical="center", wrap_text=True)
        ws.row_dimensions[r].height = calc_row_height(vals, widths, min_h=34, max_h=120)
        r += 1

    ws.freeze_panes = "C3"
    ws.auto_filter.ref = f"A2:I{r - 1}"


# ==============================================================================
# Sheet 06: 待人工评审新库（由 discover.py 实时产出，不自动污染主表）
# ==============================================================================
def build_sheet_06(
    wb: openpyxl.Workbook,
    core_repos: list[dict[str, Any]],
    aw_repos: list[dict[str, Any]],
) -> int:
    ws = wb.create_sheet("06_待人工评审新库")
    ws.views.sheetView[0].showGridLines = True

    ws.merge_cells("A1:L1")
    b1 = ws["A1"]
    b1.value = "自动挖掘发现的高潜候选新库池（经 GitHub API 实测核验 · 尚未收录至主表 · 供人工评审晋级）"
    b1.font = FONT_BANNER
    b1.fill = FILL_BANNER
    b1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 30

    headers = [
        "序号", "候选仓库", "仓库链接", "建议一级方向", "星标数 (Stars)",
        "分支数 (Forks)", "真实查看数 (Watchers)", "最近代码更新时间",
        "主要语言", "协议", "发现来源", "原始 GitHub 简介",
    ]
    widths = [6, 30, 15, 28, 14, 13, 14, 15, 14, 14, 24, 52]
    style_header_row(ws, 2, headers, widths, height=30)

    existing = {x["real_repo"].lower() for x in core_repos} | {x["real_repo"].lower() for x in aw_repos}
    noise_tokens = (
        "laravel", "blockchain", "some-many-books", "awesome-python",
        "huggingface/transformers", "prnet", "algorithms", "digital-human",
        "picotron", "recammaster", "dungeontemplatelibrary",
    )
    review_items: list[dict[str, Any]] = []
    if CANDIDATES_PATH.exists():
        raw = json.loads(CANDIDATES_PATH.read_text(encoding="utf-8"))
        for c in raw.get("candidates", []):
            if not c.get("ok"):
                continue
            if c.get("archived"):
                continue
            r_low = c["repo"].lower()
            if r_low in existing:
                continue
            if any(nt in r_low for nt in noise_tokens):
                continue
            if int(c.get("stars", 0)) < 100:
                continue
            review_items.append(c)

    review_items.sort(key=lambda x: int(x.get("stars", 0)), reverse=True)
    review_items = review_items[:80]

    for idx, it in enumerate(review_items, 1):
        r = idx + 2
        vals = [
            idx, it["repo"], "打开 GitHub ↗", it.get("suggested_direction", ""),
            int(it["stars"]), int(it["forks"]), int(it["watchers"]),
            parse_iso_date(it.get("pushed_at", "")),
            it.get("language") or "多语言",
            it.get("license") or "未声明",
            ", ".join(it.get("origins", [])[:3]),
            it.get("description") or "(无简介)",
        ]
        fill = FILL_ZEBRA if idx % 2 == 0 else FILL_WHITE
        for c, val in enumerate(vals, 1):
            cell = ws.cell(r, c, val)
            cell.fill = fill
            cell.border = GRID_BORDER
            if c == 3:
                cell.hyperlink = it["html_url"]
                cell.font = FONT_LINK
                cell.alignment = Alignment(horizontal="center", vertical="center")
            elif c in (5, 6, 7):
                cell.font = FONT_BOLD if c == 5 else FONT_BODY
                cell.alignment = Alignment(horizontal="right", vertical="center")
                cell.number_format = "#,##0"
            elif c == 8:
                cell.font = FONT_BODY
                cell.alignment = Alignment(horizontal="center", vertical="center")
                if isinstance(val, date):
                    cell.number_format = "YYYY-MM-DD"
            elif c in (1, 9, 10):
                cell.font = FONT_BODY
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.font = FONT_BOLD if c == 2 else FONT_BODY
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws.row_dimensions[r].height = calc_row_height(vals, widths, min_h=24, max_h=85)

    end_r = max(3, len(review_items) + 2)
    ws.freeze_panes = "A3"
    ws.auto_filter.ref = f"A2:L{end_r}"
    if review_items:
        ws.conditional_formatting.add(
            f"E3:E{end_r}",
            DataBarRule(start_type="num", start_value=0, end_type="max", color="3B82F6", showValue=True),
        )
    return len(review_items)


def main() -> None:
    meta = load_fetch_meta()
    wb = openpyxl.Workbook()

    build_sheet_00(wb)
    core_repos, core_last_r = build_sheet_02(wb)
    aw_repos, aw_end_r = build_sheet_03(wb)
    build_sheet_01(wb, core_repos, core_last_r, aw_end_r, len(OPEN_DATA_PORTALS), meta)
    build_sheet_04(wb)
    build_sheet_05(wb)
    review_cnt = build_sheet_06(wb, core_repos, aw_repos)

    wb.save(EXCEL_PATH)
    print(f"[OK] Excel 宝典已生成: {EXCEL_PATH}")
    print(f"     核心主表: {len(core_repos)} 库 | Awesome/SDK: {len(aw_repos)} 库 | 数据门户: {len(OPEN_DATA_PORTALS)} 个 | 待评审新库: {review_cnt} 个")


if __name__ == "__main__":
    main()
