#!/usr/bin/env python3
"""
飞书独立知识库（Wiki）+ 云文档（Docx）+ 附件（Media）+ 多维表格（Base）生产级幂等增量同步引擎
状态持久化于 `raw/feishu-sync-state.json`（已被 .gitignore 严格本地隔离，绝不推至公开 GitHub 仓）。

功能：
  1. 首次运行 `--push --yes`：创建私有独立知识空间「多维空间维度探索（自动同步）」；
     搭建完整树形节点：
       - 00 · 总览驾驶舱 (docx + 内嵌宽幅头图 PNG + Excel 146库宝典附件)
       - 01 · 核心必读 Wiki (目录页 + wiki/00~03 四篇严格降级子文档)
       - 02 · 探索日报 Daily (目录页 + daily/*.md 所有期号子文档，未来新增日报自动增量追加！)
       - 03 · 每日更新与必读索引 (bitable 多维表格，建 8 标准字段表并幂等写入记录)
  2. 二次及后续运行 `--push`：复用本地状态中的所有 token，对既有文档直接原地刷新正文（overwrite），
     仅对新增日报/Wiki 建新节点，对多维表格按「源链接」去重只增不重，实现 100% 幂等同步！
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
WIKI_DIR = ROOT_DIR / "wiki"
DAILY_DIR = ROOT_DIR / "daily"
FEISHU_MD = ROOT_DIR / "feishu" / "总览_飞书降级版.md"
FEISHU_CSV = ROOT_DIR / "feishu" / "每日更新与必读索引_多维表格导入.csv"
BANNER_PNG = ROOT_DIR / "assets" / "banner-header.png"
EXCEL_FILE = ROOT_DIR / "02_GitHub_宇宙地球与多维空间探索_全周期宝库全景图.xlsx"
STATE_PATH = ROOT_DIR / "raw" / "feishu-sync-state.json"

SPACE_NAME = "多维空间维度探索（自动同步）"
SPACE_DESC = (
    "由本地 SSOT 主盘与公开仓 baklarlren-maker/multidim-space-explorer 自动单向同步。"
    "含 0D→∞D 维度认知手册、146 实测宇宙/地球/高维开源宝库、9 模块交互实验室与每日更新索引。"
)

FM_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def get_lark_exe() -> str:
    import os

    exe = shutil.which("lark-cli.cmd") or shutil.which("lark-cli")
    if not exe:
        fallback = Path(os.environ.get("APPDATA", "")) / "npm" / "lark-cli.cmd"
        if fallback.is_file():
            return str(fallback)
        raise RuntimeError("未找到 lark-cli，请确认已安装并登录。")
    return exe


def run_lark(args: list[str], stdin_text: str | None = None, timeout: int = 90) -> dict[str, Any]:
    exe = get_lark_exe()
    cmd = [exe] + args
    res = subprocess.run(
        cmd,
        cwd=str(ROOT_DIR),
        input=stdin_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )
    out_str = (res.stdout or "").strip()
    err_str = (res.stderr or "").strip()
    if res.returncode != 0:
        raise RuntimeError(f"lark-cli 失败 (rc={res.returncode}): {' '.join(args[:4])}\nSTDOUT: {out_str[:600]}\nSTDERR: {err_str[:600]}")
    if not out_str:
        return {"ok": True}
    # 尝试解析最后一段 JSON（防止偶发前面有提示行）
    try:
        return json.loads(out_str)
    except json.JSONDecodeError:
        idx = out_str.find("{")
        if idx >= 0:
            return json.loads(out_str[idx:])
        return {"ok": True, "raw": out_str}


def load_state() -> dict[str, Any]:
    if STATE_PATH.exists():
        try:
            return json.loads(STATE_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"docs": {}, "media_uploaded": {}, "bitable": {}}


def save_state(state: dict[str, Any]) -> None:
    state["last_sync_local"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def degrade_markdown_for_feishu(raw_md: str) -> str:
    """对 wiki/daily Markdown 执行飞书兼容降级（剥离 YAML 头、移除 Mermaid、清理外链徽章与 Obsidian 双链美化）"""
    text = FM_RE.sub("", raw_md, count=1).strip()
    # 移除 mermaid 代码块（飞书不渲染）
    text = re.sub(r"```mermaid\s*\n.*?\n```\s*\n?", "", text, flags=re.DOTALL)
    # 移除 shields.io 外链图
    text = re.sub(r"!\[([^\]]*)\]\(https://img\.shields\.io/[^)]+\)", r"`\1`", text)
    # 美化 Obsidian [[双链]] 为中文书名号避免裸括号
    text = re.sub(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", lambda m: f"《{m.group(2) or m.group(1)}》", text)
    # 飞书单次 markdown 导入防超长，正常 25KB 内均可直传
    return text.strip() + "\n"


def extract_title_from_md(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    m = FM_RE.match(text)
    if m:
        for line in m.group(1).splitlines():
            if line.strip().startswith("title:"):
                return line.split(":", 1)[1].strip().strip('"').strip("'")
    return path.stem


def ensure_wiki_space(state: dict[str, Any], allow_create: bool) -> str:
    if state.get("space_id"):
        print(f"[REUSE] 复用已有飞书知识空间: {state.get('space_name')} (space_id={state['space_id']})")
        return state["space_id"]

    # 先查是否已有同名空间防止重复创建
    lst = run_lark(["wiki", "spaces", "list", "--as", "user"])
    for item in lst.get("data", {}).get("items", []):
        if item.get("name") == SPACE_NAME:
            state["space_id"] = item["space_id"]
            state["space_name"] = item["name"]
            save_state(state)
            print(f"[FOUND] 匹配到云端既有同名空间: {SPACE_NAME} (space_id={item['space_id']})")
            return item["space_id"]

    if not allow_create:
        raise RuntimeError("尚未创建知识空间，首次建仓请显式传入 --yes 确认。")

    payload = json.dumps({"name": SPACE_NAME, "description": SPACE_DESC, "open_sharing": "closed"}, ensure_ascii=False)
    res = run_lark(["wiki", "spaces", "create", "--as", "user", "--yes", "--data", "-"], stdin_text=payload)
    space = res.get("data", {}).get("space", {})
    sid = space.get("space_id")
    if not sid:
        raise RuntimeError(f"创建知识空间未返回 space_id: {res}")
    state["space_id"] = sid
    state["space_name"] = space.get("name", SPACE_NAME)
    save_state(state)
    print(f"[CREATED] 新建私有飞书知识空间: {state['space_name']} (space_id={sid})")
    return sid


def ensure_wiki_node(
    state: dict[str, Any],
    key: str,
    space_id: str,
    title: str,
    obj_type: str = "docx",
    parent_node_token: str | None = None,
) -> dict[str, str]:
    docs = state.setdefault("docs", {})
    if key in docs and docs[key].get("obj_token"):
        print(f"  [REUSE] 节点 `{title}` (obj_token={docs[key]['obj_token']})")
        return docs[key]

    body: dict[str, Any] = {"node_type": "origin", "obj_type": obj_type, "title": title}
    if parent_node_token:
        body["parent_node_token"] = parent_node_token

    res = run_lark(
        ["wiki", "nodes", "create", "--as", "user", "--space-id", space_id, "--data", "-"],
        stdin_text=json.dumps(body, ensure_ascii=False),
    )
    node = res.get("data", {}).get("node", {})
    info = {
        "title": title,
        "obj_type": obj_type,
        "node_token": node.get("node_token", ""),
        "obj_token": node.get("obj_token", ""),
        "url": node.get("url", ""),
    }
    if not info["obj_token"]:
        raise RuntimeError(f"创建节点失败 {title}: {res}")
    docs[key] = info
    save_state(state)
    print(f"  [CREATED] 节点 `{title}` ({obj_type}) -> {info['node_token']}")
    return info


def overwrite_docx_markdown(obj_token: str, md_content: str, title: str) -> None:
    # 通过 stdin 传入 UTF-8 Markdown，零转义问题
    run_lark(
        [
            "docs",
            "+update",
            "--as",
            "user",
            "--doc",
            obj_token,
            "--command",
            "overwrite",
            "--doc-format",
            "markdown",
            "--content",
            "-",
        ],
        stdin_text=md_content,
        timeout=120,
    )
    print(f"    -> 正文已同步写入: {title} ({len(md_content)} 字符)")


def insert_media_once(state: dict[str, Any], obj_token: str, media_key: str, file_path: Path, media_type: str, caption: str = "") -> None:
    if not file_path.exists():
        return
    # 每次 overwrite 首页文档后需重新附加图片与 Excel 附件（或只在新建后附加）
    rel_file = str(file_path.resolve().relative_to(ROOT_DIR.resolve()))
    args = [
        "docs",
        "+media-insert",
        "--as",
        "user",
        "--doc",
        obj_token,
        "--file",
        rel_file,
        "--type",
        media_type,
    ]
    if media_type == "image":
        args += ["--align", "center"]
        if caption:
            args += ["--caption", caption]
    else:
        args += ["--file-view", "card"]

    run_lark(args, timeout=120)
    state.setdefault("media_uploaded", {})[media_key] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    save_state(state)
    print(f"    -> 附件已嵌入文档: {file_path.name} ({media_type})")


def sync_bitable(state: dict[str, Any], base_token: str) -> None:
    bt = state.setdefault("bitable", {})
    bt["base_token"] = base_token
    table_id = bt.get("table_id")

    if not table_id:
        # 先查是否已有同名表（幂等防重）
        try:
            tlist = run_lark(["base", "+table-list", "--as", "user", "--base-token", base_token])
            for tb in tlist.get("data", {}).get("tables", tlist.get("data", {}).get("items", [])):
                if tb.get("name") == "每日更新与必读索引":
                    table_id = tb.get("id") or tb.get("table_id")
                    break
        except Exception:
            pass

    if not table_id:
        # 创建 8 标准字段业务表
        fields_schema = [
            {"name": "标题", "type": "text"},
            {"name": "日期", "type": "text"},
            {
                "name": "分类",
                "type": "select",
                "multiple": False,
                "options": [
                    {"name": "探索日报"},
                    {"name": "核心理论基石"},
                    {"name": "工具全景与路线"},
                    {"name": "学习路线图"},
                    {"name": "治理规范"},
                ],
            },
            {
                "name": "必读星级",
                "type": "select",
                "multiple": False,
                "options": [
                    {"name": "⭐⭐⭐⭐⭐ 必读基石"},
                    {"name": "⭐⭐⭐⭐ 强推精读"},
                    {"name": "⭐⭐⭐ 选读参考"},
                ],
            },
            {"name": "一句话亮点", "type": "text"},
            {"name": "所属板块", "type": "text"},
            {"name": "源链接", "type": "text"},
            {
                "name": "状态",
                "type": "select",
                "multiple": False,
                "options": [{"name": "final"}, {"name": "draft"}],
            },
        ]
        # 将 JSON 经安全参数传递，避免 cmd.exe 解析 & 符号
        fields_str = json.dumps(fields_schema, ensure_ascii=False).replace("&", "与")
        res = run_lark(
            [
                "base",
                "+table-create",
                "--as",
                "user",
                "--base-token",
                base_token,
                "--name",
                "每日更新与必读索引",
                "--fields",
                fields_str,
            ]
        )
        d = res.get("data", res)
        tbl_obj = d.get("table") or {}
        table_id = d.get("table_id") or d.get("id") or tbl_obj.get("id") or tbl_obj.get("table_id")
        if not table_id:
            raise RuntimeError(f"未能获取新建多维表格 table_id: {res}")
        print(f"  [CREATED] 多维表格业务表 `每日更新与必读索引` (table_id={table_id})")
    else:
        print(f"  [REUSE] 多维表格业务表 (table_id={table_id})")

    bt["table_id"] = table_id
    bt.setdefault("synced_sources", [])
    save_state(state)

    # 读取最新 CSV 记录，按「源链接」幂等去重，仅写入新增行
    with FEISHU_CSV.open("r", encoding="utf-8-sig") as f:
        csv_rows = list(csv.DictReader(f))

    synced_set = set(bt.get("synced_sources", []))
    to_create = []
    new_keys = []
    for row in csv_rows:
        src = row.get("源链接", "").strip()
        if not src or src in synced_set:
            continue
        to_create.append(
            {
                "标题": row["标题"],
                "日期": row["日期"],
                "分类": [row["分类"]],
                "必读星级": [row["必读星级"]],
                "一句话亮点": row["一句话亮点"],
                "所属板块": row["所属板块"],
                "源链接": src,
                "状态": [row["状态"]],
            }
        )
        new_keys.append(src)

    if to_create:
        # 清洗标题/摘要中可能触发 cmd.exe 断句的 & 字符为全角 ＆
        clean_recs = []
        for rec in to_create:
            cr = {}
            for k, v in rec.items():
                if isinstance(v, str):
                    cr[k] = v.replace("&", "＆")
                else:
                    cr[k] = v
            clean_recs.append(cr)
        payload = json.dumps({"create_records": clean_recs}, ensure_ascii=False)
        run_lark(
            [
                "base",
                "+record-batch-create",
                "--as",
                "user",
                "--base-token",
                base_token,
                "--table-id",
                table_id,
                "--json",
                payload,
            ]
        )
        bt["synced_sources"] = sorted(synced_set | set(new_keys))
        save_state(state)
        print(f"    -> 已批量写入 {len(to_create)} 条新记录至多维表格（总计 {len(bt['synced_sources'])} 条）")
    else:
        print(f"    -> 多维表格记录已是最新（共 {len(synced_set)} 条，本次 0 新增，幂等跳过）")


def do_dry_run() -> None:
    md_text = FEISHU_MD.read_text(encoding="utf-8")
    with FEISHU_CSV.open("r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    state = load_state()
    print("================ 飞书端同步预检 (DRY-RUN) ================")
    print(f"目标知识空间 : {SPACE_NAME} (当前已记录 space_id={state.get('space_id', '尚未建仓')})")
    print(f"降级总览文档 : {FEISHU_MD.name} ({len(md_text)} 字 | shields.io={md_text.count('img.shields.io')} | mermaid={md_text.count('```mermaid')})")
    print(f"多维表格记录 : {FEISHU_CSV.name} ({len(rows)} 行 × 8 标准字段)")
    print(f"待同步 Wiki  : {len(list(WIKI_DIR.glob('*.md')))} 篇 | 待同步 Daily: {len(list(DAILY_DIR.glob('*.md')))} 期")
    print("[DRY-RUN PASS] 未向飞书云端写入任何数据。正式同步请加 --push（首次建仓加 --yes）。")


def main() -> None:
    parser = argparse.ArgumentParser(description="将本地 SSOT 幂等增量同步至飞书独立知识库与多维表格")
    parser.add_argument("--dry-run", action="store_true", help="仅做本地预检不写云端")
    parser.add_argument("--push", action="store_true", help="执行真实云端同步")
    parser.add_argument("--yes", action="store_true", help="显式确认首次创建新飞书知识空间")
    args = parser.parse_args()

    if not FEISHU_MD.exists() or not FEISHU_CSV.exists():
        print("[ERROR] 请先运行 update_indexes.py 生成 feishu/ 降级包")
        sys.exit(1)

    if not args.push or args.dry_run:
        do_dry_run()
        return

    state = load_state()
    space_id = ensure_wiki_space(state, allow_create=args.yes)

    # 1. 根节点：00 · 总览驾驶舱
    n_home = ensure_wiki_node(state, "home", space_id, "00 · 多维空间维度探索 · 总览驾驶舱", "docx")
    overwrite_docx_markdown(n_home["obj_token"], FEISHU_MD.read_text(encoding="utf-8"), n_home["title"])
    insert_media_once(state, n_home["obj_token"], "banner_png", BANNER_PNG, "image", "多维空间维度探索宽幅架构头图")
    insert_media_once(state, n_home["obj_token"], "excel_vault", EXCEL_FILE, "file")

    # 2. 目录节点：01 · 核心必读 Wiki + 全部 wiki/*.md 子文档
    n_wiki_root = ensure_wiki_node(state, "wiki_root", space_id, "01 · 核心必读 Wiki（常青基石层）", "docx")
    wiki_files = sorted(WIKI_DIR.glob("*.md"))
    wiki_toc_lines = [
        "# 01 · 核心必读 Wiki 索引",
        "",
        "> 本目录由本地 `wiki/` 自动单向同步，所有文档均遵循「结论先行 + 必读星级 + `source_raw` 溯源」规范。",
        "",
    ]
    for wf in wiki_files:
        title = extract_title_from_md(wf)
        key = f"wiki/{wf.name}"
        n_doc = ensure_wiki_node(state, key, space_id, title, "docx", parent_node_token=n_wiki_root["node_token"])
        degraded = degrade_markdown_for_feishu(wf.read_text(encoding="utf-8"))
        overwrite_docx_markdown(n_doc["obj_token"], degraded, title)
        wiki_toc_lines.append(f"- **{title}**（源文件：`{key}`）")
    overwrite_docx_markdown(n_wiki_root["obj_token"], "\n".join(wiki_toc_lines) + "\n", n_wiki_root["title"])

    # 3. 目录节点：02 · 探索日报 Daily + 全部 daily/*.md 子文档
    n_daily_root = ensure_wiki_node(state, "daily_root", space_id, "02 · 探索日报 Daily（期刊周期更新）", "docx")
    daily_files = sorted(DAILY_DIR.glob("*.md"), reverse=True)
    daily_toc_lines = [
        "# 02 · 探索日报 Daily 倒序目录",
        "",
        "> 仿 `ruanyf/weekly` 期刊节奏，每期固定五大栏目（🔥核心动态 / 💡深度提炼 / 🛠️工具卡片 / 📌实测数据 / 🔗原始信源）。",
        "",
    ]
    for df in daily_files:
        title = extract_title_from_md(df)
        key = f"daily/{df.name}"
        n_doc = ensure_wiki_node(state, key, space_id, title, "docx", parent_node_token=n_daily_root["node_token"])
        degraded = degrade_markdown_for_feishu(df.read_text(encoding="utf-8"))
        overwrite_docx_markdown(n_doc["obj_token"], degraded, title)
        daily_toc_lines.append(f"- **{df.stem}** · {title}")
    overwrite_docx_markdown(n_daily_root["obj_token"], "\n".join(daily_toc_lines) + "\n", n_daily_root["title"])

    # 4. 多维表格节点：03 · 每日更新与必读索引
    n_base = ensure_wiki_node(state, "bitable_index", space_id, "03 · 每日更新与必读索引（多维表格）", "bitable")
    sync_bitable(state, n_base["obj_token"])

    print("\n================ 飞书知识库全链路同步完成 ================")
    print(f"知识空间 : {state['space_name']} (space_id={space_id})")
    print(f"总览驾驶舱: {n_home.get('url') or n_home['node_token']}")
    print(f"多维表格 : {n_base.get('url') or n_base['node_token']}")
    print(f"状态记录 : {STATE_PATH}（已由 .gitignore 保护，不入公开仓）")


if __name__ == "__main__":
    main()
