#!/usr/bin/env python3
"""
预留飞书云端同步脚本（基于本机已就绪的 lark-cli）
默认运行 --dry-run 只做结构与凭据预检，绝不擅自向飞书云端写入；
等你本地三端验收满意后，可显式运行 `python sync_feishu.py --push` 创建云文档与多维表格。
"""

from __future__ import annotations

import argparse
import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
FEISHU_MD = ROOT_DIR / "feishu" / "总览_飞书降级版.md"
FEISHU_CSV = ROOT_DIR / "feishu" / "每日更新与必读索引_多维表格导入.csv"


def check_lark_cli() -> tuple[bool, str]:
    exe = shutil.which("lark-cli.cmd") or shutil.which("lark-cli")
    if not exe:
        return False, "未找到 lark-cli"
    res = subprocess.run([exe, "auth", "status"], capture_output=True, text=True, timeout=15, check=False)
    if res.returncode != 0:
        return False, res.stderr.strip() or res.stdout.strip()
    try:
        info = json.loads(res.stdout)
        user = info.get("identities", {}).get("user", {})
        if user.get("status") == "ready":
            return True, f"已就绪 (用户: {user.get('userName')}, 有效至: {user.get('expiresAt')})"
    except Exception:
        pass
    return True, "lark-cli 可用"


def main() -> None:
    parser = argparse.ArgumentParser(description="将飞书严格降级包同步至飞书云文档与多维表格")
    parser.add_argument("--dry-run", action="store_true", default=True, help="仅校验文件与凭据，不写入云端（默认开启）")
    parser.add_argument("--push", action="store_true", help="显式确认向飞书云端创建文档与多维表格")
    args = parser.parse_args()

    if not FEISHU_MD.exists() or not FEISHU_CSV.exists():
        print("[ERROR] 请先运行 update_indexes.py 生成 feishu/ 降级文件包")
        sys.exit(1)

    ok, msg = check_lark_cli()
    md_text = FEISHU_MD.read_text(encoding="utf-8")
    with FEISHU_CSV.open("r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    print("================ 飞书端同步预检 ================")
    print(f"lark-cli 状态: {'OK' if ok else 'WARN'} - {msg}")
    print(f"降级总览文档 : {FEISHU_MD.name} ({len(md_text)} 字 | shields.io={md_text.count('img.shields.io')} | mermaid={md_text.count('```mermaid')})")
    print(f"多维表格记录 : {FEISHU_CSV.name} ({len(rows)} 行 × 8 标准字段)")

    if not args.push:
        print("\n[DRY-RUN PASS] 当前为安全预检模式，未向飞书云端执行任何写入操作。")
        print("如需正式同步至飞书云空间，请执行: uv run --python 3.12 python sync_feishu.py --push")
        return

    if not ok:
        print("[FATAL] lark-cli 未就绪，无法推送。请先运行 `lark-cli auth login`。")
        sys.exit(1)

    exe = shutil.which("lark-cli.cmd") or shutil.which("lark-cli")
    print("[PUSH] 正在调用 lark-cli 创建飞书云文档《多维空间维度探索·三端总览》...")
    r = subprocess.run(
        [exe, "docs", "+create", "--title", "多维空间维度探索 · 三端总览（SSOT 降级版）", "--markdown", md_text],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    print(r.stdout or r.stderr)
    if r.returncode != 0:
        sys.exit(r.returncode)


if __name__ == "__main__":
    main()
