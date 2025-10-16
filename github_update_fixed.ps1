# PowerShell脚本：更新已有GitHub仓库（修复版）

# 显示彩色输出函数
function Write-ColorOutput {
    param (
        [string]$Message,
        [System.ConsoleColor]$Color
    )
    
    $previousColor = $Host.UI.RawUI.ForegroundColor
    $Host.UI.RawUI.ForegroundColor = $Color
    Write-Output $Message
    $Host.UI.RawUI.ForegroundColor = $previousColor
}

Write-ColorOutput "===== 物流溯源系统 - 更新已有GitHub仓库 =====" -Color Cyan
Write-ColorOutput "此脚本将帮助您更新已存在的GitHub仓库" -Color Yellow
Write-ColorOutput "注意：请确保您已安装Git并配置好GitHub账户权限" -Color Yellow

# 检查Git是否已安装
$gitInstalled = Get-Command git -ErrorAction SilentlyContinue
if (-not $gitInstalled) {
    Write-ColorOutput "错误：未找到Git。请先安装Git并配置好环境变量。" -Color Red
    Write-ColorOutput "您可以从 https://git-scm.com/download/win 下载并安装Git" -Color Yellow
    exit 1
}

# 获取当前目录
$currentDir = Get-Location
Write-ColorOutput "当前工作目录: $currentDir" -Color Green

# 检查当前目录是否已初始化Git
if (-not (Test-Path (Join-Path $currentDir ".git"))) {
    Write-ColorOutput "当前目录未初始化Git。请选择以下选项：" -Color Yellow
    Write-ColorOutput "1. 在此目录初始化新的Git仓库并关联到已有GitHub仓库" -Color Yellow
    Write-ColorOutput "2. 克隆已有仓库到新目录（推荐）" -Color Yellow
    
    $choice = Read-Host "请输入选择 (1/2)"
    
    if ($choice -eq "1") {
        # 初始化Git仓库
        Write-ColorOutput "初始化Git仓库..." -Color Cyan
        git init
        if ($LASTEXITCODE -ne 0) {
            Write-ColorOutput "初始化Git仓库失败" -Color Red
            exit 1
        }
        
        # 配置用户信息
        Write-ColorOutput "请输入您的GitHub用户名: " -Color Yellow
        $username = Read-Host
        Write-ColorOutput "请输入您的GitHub邮箱: " -Color Yellow
        $email = Read-Host
        
        git config user.name "$username"
        git config user.email "$email"
        
        # 获取远程仓库URL
        Write-ColorOutput "请输入您的GitHub仓库URL: " -Color Green
        $repoUrl = Read-Host
        
        # 关联远程仓库
        git remote add origin $repoUrl
    } elseif ($choice -eq "2") {
        # 克隆仓库
        Write-ColorOutput "请输入您的GitHub仓库URL: " -Color Green
        $repoUrl = Read-Host
        
        Write-ColorOutput "请输入要克隆到的新目录名称: " -Color Green
        $newDir = Read-Host
        
        $cloneTarget = Join-Path $currentDir ".." $newDir
        Write-ColorOutput "正在克隆仓库到 $cloneTarget..." -Color Cyan
        git clone $repoUrl $cloneTarget
        
        if ($LASTEXITCODE -ne 0) {
            Write-ColorOutput "克隆仓库失败" -Color Red
            exit 1
        }
        
        Write-ColorOutput "仓库克隆成功！请将您的更改复制到新目录，然后在新目录中运行此脚本。" -Color Green
        exit 0
    } else {
        Write-ColorOutput "无效的选择" -Color Red
        exit 1
    }
} else {
    # 检查是否已经关联远程仓库
    $remoteExists = git remote | Select-String -Pattern "origin"
    if (-not $remoteExists) {
        Write-ColorOutput "当前Git仓库未关联远程仓库" -Color Yellow
        Write-ColorOutput "请输入您的GitHub仓库URL: " -Color Green
        $repoUrl = Read-Host
        
        # 关联远程仓库
        git remote add origin $repoUrl
    } else {
        # 显示当前远程仓库信息
        Write-ColorOutput "当前关联的远程仓库: " -Color Green
        git remote -v
    }
}

# 拉取远程仓库最新代码（避免冲突）
Write-ColorOutput "`n拉取远程仓库最新代码..." -Color Cyan
git pull origin master --rebase
if ($LASTEXITCODE -ne 0) {
    # 尝试拉取main分支
    Write-ColorOutput "拉取master分支失败，尝试拉取main分支..." -Color Yellow
    git pull origin main --rebase
    if ($LASTEXITCODE -ne 0) {
        Write-ColorOutput "拉取远程代码失败，可能存在冲突。请解决冲突后再尝试。" -Color Red
        Write-ColorOutput "提示：您可以使用 'git status' 查看冲突文件，手动解决后使用 'git add' 标记为已解决，然后使用 'git rebase --continue'" -Color Yellow
        exit 1
    }
}

# 添加更改到暂存区
Write-ColorOutput "`n添加更改到暂存区..." -Color Cyan
git add .
if ($LASTEXITCODE -ne 0) {
    Write-ColorOutput "添加文件失败" -Color Red
    exit 1
}

# 检查是否有更改
$hasChanges = git diff --cached --exit-code
if ($LASTEXITCODE -eq 0) {
    Write-ColorOutput "没有检测到任何更改，无需提交。" -Color Yellow
    exit 0
}

# 获取提交信息
Write-ColorOutput "`n请输入提交信息: " -Color Green
$commitMessage = Read-Host

if (-not $commitMessage) {
    $commitMessage = "更新项目文件"
}

# 创建提交
Write-ColorOutput "`n创建提交..." -Color Cyan
git commit -m "$commitMessage"
if ($LASTEXITCODE -ne 0) {
    Write-ColorOutput "创建提交失败" -Color Red
    exit 1
}

# 推送更改到远程仓库
Write-ColorOutput "`n推送更改到远程仓库..." -Color Cyan

# 尝试推送master分支
git push origin master
if ($LASTEXITCODE -ne 0) {
    # 尝试推送main分支
    Write-ColorOutput "推送master分支失败，尝试推送main分支..." -Color Yellow
    git push origin main
    if ($LASTEXITCODE -ne 0) {
        Write-ColorOutput "推送失败。请检查您的GitHub账户权限和网络连接。" -Color Red
        exit 1
    }
}

Write-ColorOutput "`n恭喜！项目已成功更新并推送到GitHub！" -Color Green
Write-ColorOutput "`n后续更新步骤: " -Color Yellow
Write-ColorOutput "1. 每次修改代码后，先运行 'git pull' 拉取最新代码" -Color Yellow
Write-ColorOutput "2. 使用 'git add .' 添加更改" -Color Yellow
Write-ColorOutput "3. 使用 'git commit -m \"更新说明\"' 提交更改" -Color Yellow
Write-ColorOutput "4. 使用 'git push' 推送到GitHub" -Color Yellow
Write-ColorOutput "5. 定期更新CHANGES.md文件记录新的改动" -Color Yellow

Write-ColorOutput "`n脚本执行完成！" -Color Cyan