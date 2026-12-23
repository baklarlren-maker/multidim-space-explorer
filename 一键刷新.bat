@echo off
chcp 65001 >nul
echo ====================================================================
echo   多维空间与宇宙地球开源宝库 —— 三端全链路一键刷新与同步闭环
echo   (本地 SSOT + Obsidian + GitHub 公开仓 + 飞书独立知识库/多维表格)
echo ====================================================================
echo.
set "ROOT_DIR=%~dp0"
cd /d "%ROOT_DIR%scripts"

echo [1/8] 正在通过 GitHub API 重新核验全部收录仓库（真实 Stars / Forks / Watchers）...
uv run --python 3.12 --with requests python fetch_github.py --mode curated --refresh
if errorlevel 1 (
    echo [错误] fetch_github.py 执行失败，请检查网络连接或 gh auth status
    pause
    exit /b 1
)

echo.
echo [2/8] 正在运行 25 条进阶搜索公式与 Awesome 递归，挖掘最新高潜新库...
uv run --python 3.12 --with requests python discover.py --verify-top 280
if errorlevel 1 (
    echo [警告] discover.py 部分失败，将使用已有缓存继续构建 Excel。
)

echo.
echo [3/8] 正在重建 7-Sheet 顶级 Excel 宝典...
uv run --python 3.12 --with openpyxl python build_excel.py
if errorlevel 1 (
    echo [错误] build_excel.py 执行失败！
    pause
    exit /b 1
)

echo.
echo [4/8] 正在执行 Excel 零编造、零空值与公式自检...
uv run --python 3.12 --with openpyxl python verify_excel.py
if errorlevel 1 (
    echo [警告] Excel 自检发现需要注意项，请查看上方日志。
)

echo.
echo [5/8] 正在自动回写 README.md 倒序索引并编译飞书严格降级包...
uv run --python 3.12 --with pyyaml python update_indexes.py
if errorlevel 1 (
    echo [错误] update_indexes.py 执行失败！
    pause
    exit /b 1
)

echo.
echo [6/8] 正在执行 6 项三端治理与《展示形式规范》门禁校验 (lint_vault.py)...
uv run --python 3.12 --with pyyaml python lint_vault.py
if errorlevel 1 (
    echo [错误] 门禁校验未通过，已阻断远端同步！请先按提示修正。
    pause
    exit /b 1
)

echo.
echo [7/8] 正在增量幂等同步至飞书知识库（Wiki + 多维表格 Base）...
cd /d "%ROOT_DIR%"
uv run --python 3.12 python scripts\sync_feishu.py --push
if errorlevel 1 (
    echo [警告] 飞书同步未成功，请检查 lark-cli auth status 后重试。
)

echo.
echo [8/8] 正在检查本地 Git 变更并同步推送至 GitHub 公开仓...
git status --short
set /p DO_PUSH="是否立即提交并推送变更到 GitHub (输入 Y 推送，直接回车跳过): "
if /i "%DO_PUSH%"=="Y" (
    git add -A
    git commit -m "chore: 定期全量刷新 146+ 实测宝库、索引与三端同步"
    git -c http.sslBackend=openssl push origin main
    echo [完成] GitHub 公开仓已同步至最新！
) else (
    echo [跳过] 本次未执行 GitHub 推送（可随时手动 git push）。
)

echo.
echo ====================================================================
echo   [ALL DONE] 本地 SSOT / Obsidian / 飞书 / GitHub 全链路刷新完成！
echo ====================================================================
pause
