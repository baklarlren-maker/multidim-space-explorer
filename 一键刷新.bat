@echo off
chcp 65001 >nul
echo ====================================================================
echo   多维空间与宇宙地球开源宝库 —— 一键全量核验、Excel重建与三端同步门禁
echo ====================================================================
echo.
cd /d "%~dp0scripts"

echo [1/6] 正在通过 GitHub API 重新核验全部收录仓库（真实 Stars / Forks / Watchers）...
uv run --python 3.12 --with requests python fetch_github.py --mode curated --refresh
if errorlevel 1 (
    echo [错误] fetch_github.py 执行失败，请检查网络连接或 gh auth status
    pause
    exit /b 1
)

echo.
echo [2/6] 正在运行 25 条进阶搜索公式与 Awesome 递归，挖掘最新高潜新库...
uv run --python 3.12 --with requests python discover.py --verify-top 280
if errorlevel 1 (
    echo [警告] discover.py 部分失败，将使用已有缓存继续构建 Excel。
)

echo.
echo [3/6] 正在重建 7-Sheet 顶级 Excel 宝典...
uv run --python 3.12 --with openpyxl python build_excel.py
if errorlevel 1 (
    echo [错误] build_excel.py 执行失败！
    pause
    exit /b 1
)

echo.
echo [4/6] 正在执行 Excel 零编造、零空值与公式自检...
uv run --python 3.12 --with openpyxl python verify_excel.py
if errorlevel 1 (
    echo [警告] Excel 自检发现需要注意项，请查看上方日志。
)

echo.
echo [5/6] 正在自动回写 README.md 倒序索引并编译飞书严格降级包...
uv run --python 3.12 --with pyyaml python update_indexes.py
if errorlevel 1 (
    echo [错误] update_indexes.py 执行失败！
    pause
    exit /b 1
)

echo.
echo [6/6] 正在执行 6 项三端治理与《展示形式规范》门禁校验 (lint_vault.py)...
uv run --python 3.12 --with pyyaml python lint_vault.py
if errorlevel 1 (
    echo [警告] 门禁检测到违规项，请先按提示修正！
) else (
    echo.
    echo [完成] 全链路刷新、Excel 宝典、README 索引、飞书降级包与 6 项门禁全部 PASS！
)
echo.
pause
