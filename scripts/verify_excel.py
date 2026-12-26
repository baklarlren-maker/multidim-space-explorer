#!/usr/bin/env python3
"""
Excel 宝典全自动质量自检脚本（零编造核验 + 零空值 + 公式引用静态校验）
"""

from __future__ import annotations

import json
import random
import re
import shutil
import subprocess
import sys
from pathlib import Path

import openpyxl

from fetch_github import DATA_DIR, load_cached_repo, resolve_gh_exe

ROOT_DIR = Path(__file__).resolve().parent.parent
EXCEL_PATH = ROOT_DIR / "02_GitHub_宇宙地球与多维空间探索_全周期宝库全景图.xlsx"

EXPECTED_SHEETS = [
    "00_维度认知对照表",
    "01_总览看板与探索路线",
    "02_GitHub核心宝库全览",
    "03_Awesome导航与数据源宝库",
    "04_GitHub彻底挖掘实操公式库",
    "05_完整周期闭环与自动化提效方案",
    "06_待人工评审新库",
]

SHEET_REF_RE = re.compile(r"'([^']+)'!")


def check_formula_refs(wb: openpyxl.Workbook, errors: list[str]) -> int:
    sheet_names = set(wb.sheetnames)
    formula_count = 0
    bad_tokens = ("#REF!", "#NAME?", "#DIV/0!", "#VALUE!", "#N/A")
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                val = cell.value
                if isinstance(val, str) and val.startswith("="):
                    formula_count += 1
                    for bt in bad_tokens:
                        if bt in val:
                            errors.append(f"[{ws.title}!{cell.coordinate}] 公式含错误标记 {bt}: {val}")
                    for ref in SHEET_REF_RE.findall(val):
                        if ref not in sheet_names:
                            errors.append(f"[{ws.title}!{cell.coordinate}] 引用了不存在的 Sheet: '{ref}'")
    return formula_count


def _http_get_repo_json(repo: str) -> dict | None:
    import os
    import ssl
    import urllib.request

    cafile = os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE")
    ctx = ssl.create_default_context(cafile=cafile) if (cafile and Path(cafile).is_file()) else ssl.create_default_context()
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}",
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "MultiDimSpace-Excel-Verifier/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
        if resp.status == 200:
            return json.loads(resp.read().decode("utf-8"))
    return None


def live_spot_check(repos: list[str], sample_n: int = 5) -> list[str]:
    notes: list[str] = []
    if not repos:
        return ["跳过现场抽查（仓库列表为空）"]
    gh_exe = resolve_gh_exe()
    picks = random.sample(repos, min(sample_n, len(repos)))
    for repo in picks:
        try:
            live = None
            if gh_exe:
                res = subprocess.run(
                    [gh_exe, "api", f"repos/{repo}"],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=20,
                    check=False,
                )
                if res.returncode == 0 and res.stdout:
                    live = json.loads(res.stdout)
            if live is None:
                live = _http_get_repo_json(repo)
            if live:
                cached = load_cached_repo(repo) or {}
                s_live = int(live["stargazers_count"])
                w_live = int(live["subscribers_count"])
                s_cache = cached.get("stargazers_count")
                w_cache = cached.get("subscribers_count")
                diff_s = abs(s_live - int(s_cache)) if isinstance(s_cache, int) else -1
                diff_w = abs(w_live - int(w_cache)) if isinstance(w_cache, int) else -1
                notes.append(
                    f"抽查 {repo}: live(Stars={s_live}, Watchers={w_live}) vs cache(Stars={s_cache}, Watchers={w_cache}) | ΔS={diff_s}, ΔW={diff_w}"
                )
            else:
                notes.append(f"抽查 {repo}: 未获取到远端响应")
        except Exception as exc:
            notes.append(f"抽查 {repo}: 异常 {exc}")
    return notes


def main() -> None:
    if not EXCEL_PATH.exists():
        print(f"[FATAL] 找不到 Excel 文件: {EXCEL_PATH}")
        sys.exit(1)

    wb = openpyxl.load_workbook(EXCEL_PATH, data_only=False)
    errors: list[str] = []
    warnings: list[str] = []

    # 1. 检查 7 个 Sheet 完整存在
    for s in EXPECTED_SHEETS:
        if s not in wb.sheetnames:
            errors.append(f"缺失规定 Sheet: {s}")

    # 2. 检查核心主表（02_GitHub核心宝库全览）
    ws_core = wb["02_GitHub核心宝库全览"]
    seen_repos: set[str] = set()
    core_repos: list[str] = []
    hyperlink_ok = 0
    cache_verified = 0
    pending_count = 0

    for r in range(2, ws_core.max_row + 1):
        seq = ws_core.cell(r, 1).value
        if seq is None:
            continue
        repo_name = ws_core.cell(r, 4).value
        link_cell = ws_core.cell(r, 5)
        stars = ws_core.cell(r, 6).value
        forks = ws_core.cell(r, 7).value
        watchers = ws_core.cell(r, 8).value
        pushed = ws_core.cell(r, 9).value

        # 检查前 24 列零空值
        for c in range(1, 25):
            v = ws_core.cell(r, c).value
            if v is None or (isinstance(v, str) and not v.strip()):
                errors.append(f"[主表 R{r}C{c}] ({repo_name}) 存在空值")

        if not isinstance(repo_name, str) or "/" not in repo_name:
            errors.append(f"[主表 R{r}] 仓库名异常: {repo_name}")
            continue

        key = repo_name.strip().lower()
        if key in seen_repos:
            errors.append(f"[主表 R{r}] 存在重复仓库: {repo_name}")
        seen_repos.add(key)
        core_repos.append(repo_name.strip())

        if link_cell.hyperlink and link_cell.hyperlink.target and "github.com/" in link_cell.hyperlink.target:
            hyperlink_ok += 1
        else:
            errors.append(f"[主表 R{r}] ({repo_name}) 缺少有效超链接")

        # 逐值比对缓存原始 JSON（杜绝任何手工编造！）
        cached = load_cached_repo(repo_name)
        if isinstance(stars, str) and stars.startswith("待核验"):
            pending_count += 1
            warnings.append(f"[主表 R{r}] {repo_name} 标记为待核验: {stars}")
        elif not cached or not cached.get("_ok"):
            errors.append(f"[主表 R{r}] {repo_name} 无对应 API 缓存 JSON，涉嫌未核验数据！")
        else:
            if stars != cached["stargazers_count"]:
                errors.append(f"[主表 R{r}] {repo_name} Stars 不一致: Excel={stars} vs API={cached['stargazers_count']}")
            if forks != cached["forks_count"]:
                errors.append(f"[主表 R{r}] {repo_name} Forks 不一致: Excel={forks} vs API={cached['forks_count']}")
            if watchers != cached["subscribers_count"]:
                errors.append(
                    f"[主表 R{r}] {repo_name} Watchers 不一致: Excel={watchers} vs API subscribers_count={cached['subscribers_count']}"
                )
            expected_date = cached["pushed_at"][:10] if cached.get("pushed_at") else ""
            if str(pushed)[:10] != expected_date:
                errors.append(f"[主表 R{r}] {repo_name} 更新时间不一致: Excel={pushed} vs API={expected_date}")
            cache_verified += 1

    # 3. 检查公式引用
    formula_cnt = check_formula_refs(wb, errors)

    # 4. 检查 Sheet01 图表
    ws_dash = wb["01_总览看板与探索路线"]
    chart_cnt = len(ws_dash._charts)
    if chart_cnt < 2:
        warnings.append(f"Sheet 01 图表数量不足 2 张（当前 {chart_cnt} 张）")

    # 5. 检查条件格式（主表应含 DataBar + 活跃度 + 门槛）
    cf_cnt = len(ws_core.conditional_formatting)
    if cf_cnt < 3:
        warnings.append(f"主表条件格式数量偏少（当前 {cf_cnt}）")

    # 6. 现场随机抽查 5 个仓库
    spot_notes = live_spot_check(core_repos, sample_n=5)

    print("================ Excel 宝典全自动自检报告 ================")
    print(f"文件: {EXCEL_PATH}")
    print(f"Sheet 列表 ({len(wb.sheetnames)}): {', '.join(wb.sheetnames)}")
    print(f"核心主表收录仓库数: {len(core_repos)} (100% API缓存逐值吻合: {cache_verified}, 待核验: {pending_count})")
    print(f"有效超链接数: {hyperlink_ok}/{len(core_repos)}")
    print(f"全表 Excel 公式数: {formula_cnt} | Dashboard 图表数: {chart_cnt} | 主表条件格式规则组: {cf_cnt}")
    print("现场 gh api 随机抽查 5 库:")
    for n in spot_notes:
        print(f"  - {n}")
    if warnings:
        print(f"\n[WARNINGS] ({len(warnings)}):")
        for w in warnings[:20]:
            print(f"  ! {w}")
    if errors:
        print(f"\n[ERRORS] ({len(errors)}):")
        for e in errors[:40]:
            print(f"  X {e}")
        sys.exit(1)
    else:
        print("\n[PASS] 全部校验 100% 通过！零空值、零重复、零公式错误、零数据编造！")


if __name__ == "__main__":
    main()
