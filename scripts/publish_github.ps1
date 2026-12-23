# 预留：一键创建 GitHub 公开专题库并推送上线脚本
# 使用前请确认：
#   1. 已运行 scripts/lint_vault.py 全部 PASS
#   2. 如需开启 README.md 顶部动态 Stars/Forks 徽章，推送后取消注释即可
# 运行方式：右键 PowerShell 运行，或在终端执行 .\scripts\publish_github.ps1

param(
    [string]$RepoName = "multidim-space-explorer",
    [string]$Description = "多维空间维度探索 (0D→∞D) × 146 实测宇宙/地球/高维开源宝库 × 9 模块离线交互沙盒 × 三大真实数据 MVP"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "[1/3] 推送前强制执行 6 项治理门禁..." -ForegroundColor Cyan
uv run --python 3.12 --with pyyaml python scripts\lint_vault.py

Write-Host "[2/3] 检查本地 Git 提交状态..." -ForegroundColor Cyan
git status -s
$confirm = Read-Host "确认新建公开仓 baklarlren-maker/$RepoName 并推送吗？(输入 YES 继续)"
if ($confirm -ne "YES") {
    Write-Host "已取消推送。" -ForegroundColor Yellow
    exit 0
}

Write-Host "[3/3] 创建公开仓库并推送 main 分支..." -ForegroundColor Cyan
gh repo create "baklarlren-maker/$RepoName" --public --description $Description --source . --remote origin --push
Write-Host "[OK] 已上线: https://github.com/baklarlren-maker/$RepoName" -ForegroundColor Green
