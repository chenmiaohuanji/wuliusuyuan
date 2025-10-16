# 简化版GitHub更新脚本

# 检查Git是否已安装
$gitInstalled = Get-Command git -ErrorAction SilentlyContinue
if (-not $gitInstalled) {
    Write-Host "错误：未找到Git。请先安装Git并配置好环境变量。"
    exit 1
}

# 获取当前目录
$currentDir = Get-Location
Write-Host "当前工作目录: $currentDir"

# 检查Git仓库
if (-not (Test-Path (Join-Path $currentDir ".git"))) {
    Write-Host "当前目录未初始化Git，初始化仓库..."
    git init
    if ($LASTEXITCODE -ne 0) { Write-Host "初始化失败"; exit 1 }
    
    # 配置用户信息
    $username = Read-Host "请输入您的GitHub用户名"
    $email = Read-Host "请输入您的GitHub邮箱"
    git config user.name "$username"
    git config user.email "$email"
    
    # 关联远程仓库
    $repoUrl = Read-Host "请输入GitHub仓库URL"
    git remote add origin $repoUrl
}

# 拉取最新代码
Write-Host "拉取最新代码..."
git pull origin master --rebase 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "尝试拉取main分支..."
    git pull origin main --rebase 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "拉取失败，请手动解决冲突"
        exit 1
    }
}

# 添加更改
Write-Host "添加更改..."
git add .

# 获取提交信息
$commitMessage = Read-Host "请输入提交信息（默认为'更新项目文件'）"
if (-not $commitMessage) { $commitMessage = "更新项目文件" }

# 提交更改
git commit -m "$commitMessage"
if ($LASTEXITCODE -ne 0) { Write-Host "提交失败"; exit 1 }

# 推送更改
Write-Host "推送更改..."
git push origin master 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "尝试推送main分支..."
    git push origin main 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "推送失败，请检查权限"
        exit 1
    }
}

Write-Host "成功！项目已更新并推送到GitHub。"