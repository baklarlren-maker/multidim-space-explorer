#!/usr/bin/env python3
"""
安全注册本地目录为 Obsidian 桌面端独立 Vault（自动备份原 obsidian.json，零破坏、幂等执行）
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import time
from pathlib import Path

VAULT_PATH = Path(__file__).resolve().parent.parent
OB_CONFIG = Path(os.environ.get("APPDATA", "")) / "obsidian" / "obsidian.json"


def main() -> None:
    if not OB_CONFIG.exists():
        raise FileNotFoundError(f"未找到 Obsidian 配置文件: {OB_CONFIG}")

    # 1. 自动备份原始注册表
    bak = OB_CONFIG.with_suffix(".json.bak")
    shutil.copy2(OB_CONFIG, bak)
    print(f"[OK] 已备份原配置至: {bak}")

    data = json.loads(OB_CONFIG.read_text(encoding="utf-8"))
    vaults = data.setdefault("vaults", {})

    target_norm = str(VAULT_PATH.resolve()).lower()
    existing_id = None
    for vid, info in vaults.items():
        if str(Path(info.get("path", "")).resolve()).lower() == target_norm:
            existing_id = vid
            break

    now_ms = int(time.time() * 1000)
    if existing_id:
        vaults[existing_id]["ts"] = now_ms
        print(f"[OK] 本目录已在 Obsidian 注册表内 (id={existing_id})，已刷新时间戳。")
    else:
        vid = hashlib.md5(str(VAULT_PATH.resolve()).encode("utf-8")).hexdigest()[:16]
        vaults[vid] = {
            "path": str(VAULT_PATH.resolve()),
            "ts": now_ms,
        }
        print(f"[OK] 已将本目录注册为 Obsidian 独立 Vault (id={vid}): {VAULT_PATH.resolve()}")

    OB_CONFIG.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    # 校验回读
    reloaded = json.loads(OB_CONFIG.read_text(encoding="utf-8"))
    print(f"[VERIFY] Obsidian 当前共注册 {len(reloaded['vaults'])} 个 Vault:")
    for k, v in reloaded["vaults"].items():
        print(f"  - {k}: {v.get('path')}")


if __name__ == "__main__":
    main()
