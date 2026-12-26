#!/usr/bin/env python3
"""
GitHub 仓库真实数据抓取与断点缓存引擎（零编造铁律）
- 优先通过 `gh auth token` 获取 Token（5000 次/小时），其次读取 GITHUB_TOKEN / GH_TOKEN；
  若均未设置则自动降级为未认证模式（带限流退避与断点缓存）。
- 强制使用单仓库 REST API `GET /repos/{owner}/{repo}` 获取真实 Watchers 字段 `subscribers_count`
  （绝不使用作为 stargazers_count 历史别名的 watchers_count）。
- 每个仓库原始响应缓存至 `data/cache/repos/{owner}__{repo}.json`，实现 100% 可追溯。
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import requests
except ImportError:
    requests = None  # type: ignore

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "raw" / "github-api"
CACHE_DIR = DATA_DIR / "cache" / "repos"
README_CACHE_DIR = DATA_DIR / "cache" / "readmes"
META_PATH = DATA_DIR / "fetch_meta.json"
LOG_PATH = DATA_DIR / "run_log.txt"

API_BASE = "https://api.github.com"


def log_msg(msg: str) -> None:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def resolve_gh_exe() -> str | None:
    """优先使用当前 PATH 中的 gh（含已认证插件包装器），若未在 PATH 中则回退系统安装目录"""
    found = shutil.which("gh") or shutil.which("gh.exe")
    if found:
        return found
    candidates = [
        Path(r"C:\Program Files\GitHub CLI\gh.exe"),
        Path(r"C:\Program Files (x86)\GitHub CLI\gh.exe"),
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "GitHub CLI" / "gh.exe",
        Path(os.environ.get("USERPROFILE", "")) / "scoop" / "shims" / "gh.exe",
    ]
    for c in candidates:
        if c.is_file():
            return str(c)
    return None


def get_github_token() -> tuple[str | None, str]:
    """返回 (token, source)"""
    for env_name in ("GITHUB_TOKEN", "GH_TOKEN"):
        val = os.environ.get(env_name, "").strip()
        if val:
            return val, f"env:{env_name}"
    try:
        gh_exe = resolve_gh_exe() or "gh"
        res = subprocess.run(
            [gh_exe, "auth", "token"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
            check=False,
        )
        tok = (res.stdout or "").strip()
        if res.returncode == 0 and tok:
            return tok, "gh_cli"
    except Exception:
        pass
    return None, "unauthenticated"


def build_session(token: str | None) -> requests.Session:
    sess = requests.Session()
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "MultiDimSpace-GitHub-Explorer/1.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    sess.headers.update(headers)
    return sess


def repo_cache_path(full_name: str) -> Path:
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", full_name.strip().replace("/", "__"))
    return CACHE_DIR / f"{safe.lower()}.json"


def readme_cache_path(full_name: str) -> Path:
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", full_name.strip().replace("/", "__"))
    return README_CACHE_DIR / f"{safe.lower()}.txt"


def is_cache_fresh(path: Path, max_age_hours: float) -> bool:
    if not path.exists():
        return False
    if max_age_hours <= 0:
        return False
    age_sec = time.time() - path.stat().st_mtime
    return age_sec < max_age_hours * 3600


def handle_rate_limit(resp: requests.Response, authenticated: bool) -> bool:
    """检查是否触发限流；若是则等待或返回 False 表示需重试"""
    remaining = resp.headers.get("X-RateLimit-Remaining")
    reset_ts = resp.headers.get("X-RateLimit-Reset")
    if resp.status_code in (403, 429) and remaining == "0":
        wait_s = 60
        if reset_ts and reset_ts.isdigit():
            wait_s = max(5, int(reset_ts) - int(time.time()) + 3)
        if not authenticated and wait_s > 120:
            log_msg(f"未认证 API 配额耗尽，需等待 {wait_s}s，已保留当前缓存并中止后续请求。")
            return False
        cap_wait = min(wait_s, 120)
        log_msg(f"触发 GitHub API 速率限制，休眠 {cap_wait}s 后重试...")
        time.sleep(cap_wait)
        return True
    return False


def fetch_repo(
    sess: requests.Session,
    full_name: str,
    authenticated: bool,
    max_age_hours: float = 24.0,
    force: bool = False,
) -> dict[str, Any]:
    """抓取单个仓库真实元数据并落盘缓存"""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    full_name = full_name.strip().strip("/")
    cpath = repo_cache_path(full_name)

    if not force and is_cache_fresh(cpath, max_age_hours):
        try:
            cached = json.loads(cpath.read_text(encoding="utf-8"))
            if cached.get("_ok") is True and "subscribers_count" in cached:
                return cached
        except Exception:
            pass

    url = f"{API_BASE}/repos/{full_name}"
    last_err = ""
    for attempt in range(3):
        try:
            resp = sess.get(url, timeout=20)
            if resp.status_code == 200:
                raw = resp.json()
                # 防坑断言：真实 Watchers 必须是 subscribers_count，而非 watchers_count
                assert "subscribers_count" in raw, f"API 响应缺少 subscribers_count: {full_name}"
                record = {
                    "_ok": True,
                    "_requested_name": full_name,
                    "_fetched_at_utc": datetime.now(timezone.utc).isoformat(),
                    "_api_url": url,
                    "full_name": raw["full_name"],
                    "html_url": raw["html_url"],
                    "description": raw.get("description") or "",
                    "homepage": raw.get("homepage") or "",
                    "stargazers_count": int(raw["stargazers_count"]),
                    "forks_count": int(raw["forks_count"]),
                    "subscribers_count": int(raw["subscribers_count"]),
                    "open_issues_count": int(raw.get("open_issues_count", 0)),
                    "pushed_at": raw.get("pushed_at") or "",
                    "created_at": raw.get("created_at") or "",
                    "updated_at": raw.get("updated_at") or "",
                    "language": raw.get("language") or "多语言/文档",
                    "topics": raw.get("topics") or [],
                    "license": (raw.get("license") or {}).get("spdx_id")
                    or (raw.get("license") or {}).get("name")
                    or "未声明",
                    "archived": bool(raw.get("archived", False)),
                    "disabled": bool(raw.get("disabled", False)),
                    "fork": bool(raw.get("fork", False)),
                    "default_branch": raw.get("default_branch") or "main",
                    "size_kb": int(raw.get("size", 0)),
                }
                cpath.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
                # 若发生了重定向/更名，额外写一份真实名缓存以便复用
                real_path = repo_cache_path(record["full_name"])
                if real_path != cpath:
                    real_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
                return record
            if resp.status_code == 404:
                err_rec = {
                    "_ok": False,
                    "_requested_name": full_name,
                    "_fetched_at_utc": datetime.now(timezone.utc).isoformat(),
                    "_error": "HTTP 404 Not Found",
                }
                cpath.write_text(json.dumps(err_rec, ensure_ascii=False, indent=2), encoding="utf-8")
                return err_rec
            if resp.status_code in (403, 429):
                if handle_rate_limit(resp, authenticated):
                    continue
                last_err = f"HTTP {resp.status_code} RateLimited"
                break
            last_err = f"HTTP {resp.status_code}"
            time.sleep(2 * (attempt + 1))
        except requests.RequestException as exc:
            last_err = f"NetworkError:{type(exc).__name__}"
            time.sleep(2 * (attempt + 1))

    err_rec = {
        "_ok": False,
        "_requested_name": full_name,
        "_fetched_at_utc": datetime.now(timezone.utc).isoformat(),
        "_error": last_err or "UnknownError",
    }
    cpath.write_text(json.dumps(err_rec, ensure_ascii=False, indent=2), encoding="utf-8")
    return err_rec


def fetch_readme_snippet(
    sess: requests.Session,
    full_name: str,
    max_chars: int = 3000,
    force: bool = False,
) -> str:
    """抓取仓库 README 文本片段（缓存，供递归提取与准确评估）"""
    README_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    rpath = readme_cache_path(full_name)
    if not force and rpath.exists():
        return rpath.read_text(encoding="utf-8", errors="ignore")[:max_chars]

    url = f"{API_BASE}/repos/{full_name}/readme"
    try:
        resp = sess.get(url, timeout=20)
        if resp.status_code == 200:
            data = resp.json()
            content = data.get("content", "")
            encoding = data.get("encoding", "")
            if encoding == "base64" and content:
                text = base64.b64decode(content).decode("utf-8", errors="ignore")
                rpath.write_text(text, encoding="utf-8")
                return text[:max_chars]
    except Exception:
        pass
    return ""


def load_cached_repo(full_name: str) -> dict[str, Any] | None:
    cpath = repo_cache_path(full_name)
    if not cpath.exists():
        return None
    try:
        return json.loads(cpath.read_text(encoding="utf-8"))
    except Exception:
        return None


def write_fetch_meta(sess: requests.Session, token_source: str, extra: dict[str, Any] | None = None) -> dict[str, Any]:
    rate_info = {}
    try:
        r = sess.get(f"{API_BASE}/rate_limit", timeout=15)
        if r.status_code == 200:
            core = r.json().get("resources", {}).get("core", {})
            rate_info = {
                "limit": core.get("limit"),
                "remaining": core.get("remaining"),
                "reset": core.get("reset"),
            }
    except Exception:
        pass

    now_local = datetime.now().astimezone()
    meta = {
        "fetched_at_local": now_local.strftime("%Y-%m-%d %H:%M:%S"),
        "fetched_date": now_local.strftime("%Y-%m-%d"),
        "fetched_at_utc": datetime.now(timezone.utc).isoformat(),
        "token_source": token_source,
        "rate_limit": rate_info,
    }
    if extra:
        meta.update(extra)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def collect_target_repos(mode: str) -> list[str]:
    repos: list[str] = []
    if mode in ("curated", "all"):
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import curation  # type: ignore

            for item in getattr(curation, "CORE_REPOS", []):
                repos.append(item["repo"])
            for item in getattr(curation, "AWESOME_REPOS", []):
                repos.append(item["repo"])
        except Exception as exc:
            log_msg(f"读取 curation.py 跳过: {exc}")

    if mode in ("candidates", "all"):
        cand_path = DATA_DIR / "candidates.json"
        if cand_path.exists():
            data = json.loads(cand_path.read_text(encoding="utf-8"))
            for item in data.get("candidates", []):
                if item.get("repo"):
                    repos.append(item["repo"])

    # 去重保序（大小写无关）
    seen: set[str] = set()
    uniq: list[str] = []
    for r in repos:
        key = r.strip().lower()
        if key and "/" in key and key not in seen:
            seen.add(key)
            uniq.append(r.strip())
    return uniq


def main() -> None:
    parser = argparse.ArgumentParser(description="批量核验 GitHub 仓库真实数据")
    parser.add_argument("--mode", choices=["curated", "candidates", "all"], default="all")
    parser.add_argument("--refresh", action="store_true", help="忽略缓存强制重新抓取")
    parser.add_argument("--max-age-hours", type=float, default=24.0)
    parser.add_argument("--limit", type=int, default=0, help="限制抓取数量（调试用）")
    parser.add_argument("--with-readme", action="store_true", help="同时抓取 README")
    args = parser.parse_args()

    token, source = get_github_token()
    authenticated = bool(token)
    sess = build_session(token)
    log_msg(f"启动 fetch_github.py | auth={source} | mode={args.mode} | refresh={args.refresh}")

    targets = collect_target_repos(args.mode)
    if args.limit > 0:
        targets = targets[: args.limit]

    log_msg(f"待核验仓库数: {len(targets)}")
    ok_cnt = 0
    err_cnt = 0
    for idx, repo in enumerate(targets, 1):
        rec = fetch_repo(
            sess,
            repo,
            authenticated=authenticated,
            max_age_hours=args.max_age_hours,
            force=args.refresh,
        )
        if rec.get("_ok"):
            ok_cnt += 1
            if args.with_readme:
                fetch_readme_snippet(sess, rec["full_name"], max_chars=4000, force=args.refresh)
        else:
            err_cnt += 1
            log_msg(f"  [失败] {repo}: {rec.get('_error')}")

        if not authenticated:
            time.sleep(61)
        elif idx % 25 == 0:
            log_msg(f"  进度: {idx}/{len(targets)} (成功 {ok_cnt}, 失败 {err_cnt})")

    meta = write_fetch_meta(
        sess,
        source,
        extra={"mode": args.mode, "total_checked": len(targets), "ok_count": ok_cnt, "error_count": err_cnt},
    )
    log_msg(
        f"核验完成: 成功 {ok_cnt}/{len(targets)}，失败 {err_cnt}，剩余配额 {meta.get('rate_limit', {}).get('remaining')}"
    )


if __name__ == "__main__":
    main()
