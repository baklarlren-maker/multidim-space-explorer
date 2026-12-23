#!/usr/bin/env python3
"""
单一真相源（SSOT）自动索引回写与飞书三端降级编译器：
  1. 扫描 wiki/*.md 与 daily/*.md 的 YAML Frontmatter，提取标题、日期、分类、必读星级、摘要与溯源；
  2. 自动回写 README.md 中的 <!-- WIKI_INDEX_START/END --> 与 <!-- DAILY_INDEX_START/END -->（倒序 Top 10）；
  3. 自动从 README.md 编译生成严格降级的 feishu/总览_飞书降级版.md：
     - 零 shields.io 外链 SVG 徽章
     - 零 ```mermaid 代码块（仅保留 ASCII 架构图底座）
     - 零 <picture>/<svg> 标签，顶底分隔条降级为纯文本分隔线
     - 保持章节顺序、事实结论与口径 100% 与主源一致！
  4. 自动导出 feishu/每日更新与必读索引_多维表格导入.csv（8 个标准飞书多维表格字段）。
运行方式：
  uv run --python 3.12 --with pyyaml python update_indexes.py
"""

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Any

import yaml

ROOT_DIR = Path(__file__).resolve().parent.parent
WIKI_DIR = ROOT_DIR / "wiki"
DAILY_DIR = ROOT_DIR / "daily"
FEISHU_DIR = ROOT_DIR / "feishu"
README_PATH = ROOT_DIR / "README.md"
FEISHU_MD_PATH = FEISHU_DIR / "总览_飞书降级版.md"
FEISHU_CSV_PATH = FEISHU_DIR / "每日更新与必读索引_多维表格导入.csv"

FM_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def parse_frontmatter(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    m = FM_RE.match(text)
    if not m:
        return {}
    try:
        data = yaml.safe_load(m.group(1)) or {}
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def stars_str(n: Any) -> str:
    try:
        k = max(1, min(5, int(n)))
    except Exception:
        k = 3
    label = {5: "必读基石", 4: "强推精读", 3: "选读参考"}.get(k, "选读参考")
    return f"{'⭐' * k} {label}"


def collect_docs(folder: Path, rel_prefix: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    if not folder.exists():
        return items
    for p in sorted(folder.glob("*.md")):
        fm = parse_frontmatter(p)
        if not fm:
            continue
        raw_sources = fm.get("source_raw", [])
        if isinstance(raw_sources, str):
            raw_sources = [raw_sources]
        items.append(
            {
                "file": p.name,
                "rel_path": f"{rel_prefix}/{p.name}",
                "title": str(fm.get("title", p.stem)),
                "date": str(fm.get("date", "")),
                "issue": str(fm.get("issue", "")),
                "category": str(fm.get("category", "未分类")),
                "stars": int(fm.get("stars", 3)),
                "priority": str(fm.get("priority") or stars_str(fm.get("stars", 3))),
                "status": str(fm.get("status", "final")),
                "summary": str(fm.get("summary", "")).strip(),
                "source_raw": raw_sources,
            }
        )
    return items


def replace_block(content: str, start_marker: str, end_marker: str, new_body: str) -> str:
    pattern = re.compile(
        re.escape(start_marker) + r".*?" + re.escape(end_marker),
        re.DOTALL,
    )
    replacement = f"{start_marker}\n{new_body.strip()}\n{end_marker}"
    if not pattern.search(content):
        raise ValueError(f"README.md 中未找到自动回写锚点: {start_marker}")
    return pattern.sub(replacement, content, count=1)


def build_wiki_table(wikis: list[dict[str, Any]]) -> str:
    # 按星级降序，再按文件名升序
    ordered = sorted(wikis, key=lambda x: (-x["stars"], x["file"]))
    lines = [
        "| 必读星级 | 常青必读文档（Obsidian / GitHub 双兼容） | 分类 | 一句话核心价值 | 原始溯源 |",
        "|---|---|---|---|---|",
    ]
    for it in ordered:
        src = it["source_raw"][0] if it["source_raw"] else "-"
        lines.append(
            f"| {it['priority']} | [{it['title']}]({it['rel_path']}) | {it['category']} | {it['summary']} | `{src}` |"
        )
    return "\n".join(lines)


def build_daily_table(dailies: list[dict[str, Any]], top_n: int = 10) -> str:
    ordered = sorted(dailies, key=lambda x: (x["date"], x["file"]), reverse=True)[:top_n]
    lines = [
        "| 日期 | 期号 / 标题 | 必读星级 | 一句话核心摘要 | 状态 |",
        "|---|---|---|---|---|",
    ]
    for it in ordered:
        lines.append(
            f"| {it['date']} | [{it['title']}]({it['rel_path']}) | {it['priority']} | {it['summary']} | `{it['status']}` |"
        )
    return "\n".join(lines)


def compile_feishu_markdown(readme_text: str) -> str:
    """将 README.md 严格降级编译为飞书云文档版：零外链 SVG、零 Mermaid、零 HTML 标签残留"""
    out = readme_text

    # 1. 移除 HTML 注释
    out = re.sub(r"<!--.*?-->", "", out, flags=re.DOTALL)
    # 2. 替换 <picture>...</picture> 分隔条为简洁分割线
    out = re.sub(r"<picture>.*?</picture>", "---", out, flags=re.DOTALL)
    # 3. 转换居中标题/副标/头图/落款 HTML 为标准 Markdown
    out = re.sub(r'<h1 align="center">(.*?)</h1>', r"# \1", out)
    out = re.sub(r'<p align="center"><strong>(.*?)</strong></p>', r"**\1**", out)
    out = re.sub(
        r'<p align="center">\s*<img src="assets/banner-header\.png"[^>]*/>\s*</p>',
        "> [飞书内嵌头图位：请上传本地 `assets/banner-header.png`（1600×420 深空宽幅架构头图）]",
        out,
        flags=re.DOTALL,
    )
    # 4. 替换顶部 shields.io 徽章段落为纯文字状态摘要条
    out = re.sub(
        r'<p align="center">\s*(?:<img src="https://img\.shields\.io/.*?\n\s*)+</p>',
        "> **当前状态（纯文字降级）**：状态 `Active Updating` ｜ 运行环境 `Python 3.12 (uv)` ｜ 知识载体 `Markdown / Obsidian` ｜ 交互引擎 `HTML5 Canvas` ｜ 已核验核心库 `146 Core`",
        out,
        flags=re.DOTALL,
    )
    # 5. 移除顶部锚点 HTML 导航块（飞书自带右侧大纲目录）
    out = re.sub(r'<p align="center">\s*<a href="#.*?</p>', "", out, flags=re.DOTALL)
    out = re.sub(r'<p align="center"><sub>(.*?)</sub></p>', r"---\n*\1*", out)

    # 6. 移除 ```mermaid ... ``` 代码块（飞书不渲染 Mermaid，保留紧随其后的 ASCII 架构图！）
    out = re.sub(r"```mermaid\s*\n.*?\n```\s*\n?", "", out, flags=re.DOTALL)

    # 7. 将工具栈矩阵表里的 Markdown shields.io 徽章图列替换为纯文字标记（彻底做到 0 外链图）
    out = re.sub(r"!\[([^\]]+)\]\(https://img\.shields\.io/[^)]+\)", r"`\1`", out)
    out = out.replace("| 视觉增强徽章 |", "| 真实工具标签（纯文字降级） |")
    out = out.replace("下方同时提供 Mermaid 图（GitHub/Obsidian 渲染）与 ASCII 文本图（飞书/离线降级底座）：", "飞书端自动降级为纯文本 ASCII 架构图（与 GitHub/Obsidian 逻辑 100% 一致）：")

    # 8. 合并多余空行并加顶部飞书同步声明头
    out = re.sub(r"\n{3,}", "\n\n", out).strip()
    header_note = (
        "> **飞书严格降级版声明**：本文档由 `scripts/update_indexes.py` 从单一真相源 `README.md` 自动编译生成。"
        "已自动移除全部 `shields.io` 外链 SVG 徽章与 `mermaid` 代码块，转为纯文字表格 + ASCII 架构图，确保飞书桌面端与手机端 100% 清晰无乱码，内容口径与 GitHub/Obsidian 完全一致。\n\n"
    )
    return header_note + out + "\n"


def export_feishu_bitable_csv(wikis: list[dict[str, Any]], dailies: list[dict[str, Any]]) -> int:
    FEISHU_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    # 先写日报（按日期倒序），再写常青必读 wiki（按星级降序）
    for it in sorted(dailies, key=lambda x: (x["date"], x["file"]), reverse=True):
        rows.append(
            {
                "日期": it["date"],
                "标题": it["title"],
                "分类": it["category"],
                "必读星级": it["priority"],
                "一句话亮点": it["summary"],
                "所属板块": "多维空间维度探索",
                "源链接": it["rel_path"],
                "状态": it["status"],
            }
        )
    for it in sorted(wikis, key=lambda x: (-x["stars"], x["file"])):
        rows.append(
            {
                "日期": it["date"],
                "标题": it["title"],
                "分类": it["category"],
                "必读星级": it["priority"],
                "一句话亮点": it["summary"],
                "所属板块": "多维空间维度探索",
                "源链接": it["rel_path"],
                "状态": it["status"],
            }
        )

    fieldnames = ["日期", "标题", "分类", "必读星级", "一句话亮点", "所属板块", "源链接", "状态"]
    with FEISHU_CSV_PATH.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def main() -> None:
    wikis = collect_docs(WIKI_DIR, "wiki")
    dailies = collect_docs(DAILY_DIR, "daily")

    readme = README_PATH.read_text(encoding="utf-8")
    readme = replace_block(readme, "<!-- WIKI_INDEX_START -->", "<!-- WIKI_INDEX_END -->", build_wiki_table(wikis))
    readme = replace_block(readme, "<!-- DAILY_INDEX_START -->", "<!-- DAILY_INDEX_END -->", build_daily_table(dailies, top_n=10))
    README_PATH.write_text(readme, encoding="utf-8")

    FEISHU_DIR.mkdir(parents=True, exist_ok=True)
    feishu_md = compile_feishu_markdown(readme)
    FEISHU_MD_PATH.write_text(feishu_md, encoding="utf-8")

    row_cnt = export_feishu_bitable_csv(wikis, dailies)
    print(f"[OK] README.md 索引已自动回写（wiki {len(wikis)} 篇 · daily {len(dailies)} 期）")
    print(f"[OK] 飞书严格降级总览已编译: {FEISHU_MD_PATH}")
    print(f"[OK] 飞书多维表格导入 CSV 已导出: {FEISHU_CSV_PATH} ({row_cnt} 条记录)")


if __name__ == "__main__":
    main()
