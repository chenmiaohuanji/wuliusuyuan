# Enhanced GitHub Update Script
# This script helps initialize, commit and push your project to GitHub
# Features: Network testing, branch management, and detailed error handling
# Note: If you encounter connection issues, please check your internet connection, firewall settings,
#       and consider using a VPN if needed. GitHub connections are sometimes blocked in certain regions.

# Check if Git is installed
$gitInstalled = Get-Command git -ErrorAction SilentlyContinue
if (-not $gitInstalled) {
    Write-Host "Error: Git not found. Please install Git first."
    exit 1
}

Write-Host "===== GitHub Project Update Helper ====="

# Get current directory
$currentDir = Get-Location
Write-Host "Current directory: $currentDir"

# Check if directory has Git repository
$isNewRepo = $false
if (-not (Test-Path (Join-Path $currentDir ".git"))) {
    Write-Host "Initializing new Git repository..."
    git init
    if ($LASTEXITCODE -ne 0) { Write-Host "Initialization failed"; exit 1 }
    $isNewRepo = $true
    
    # Configure user info
    $username = Read-Host "Enter your GitHub username"
    $email = Read-Host "Enter your GitHub email"
    git config user.name "$username"
    git config user.email "$email"
    
    # Add remote repository
    $repoUrl = Read-Host "Enter GitHub repository URL"
    git remote add origin $repoUrl
} else {
    # Show current branch info
    $currentBranch = git rev-parse --abbrev-ref HEAD
    Write-Host "Current branch: $currentBranch"
    
    # Show remote info
    $remoteUrl = git config --get remote.origin.url
    if ($remoteUrl) {
        Write-Host "Remote repository: $remoteUrl"
    } else {
        Write-Host "No remote repository configured."
        $repoUrl = Read-Host "Enter GitHub repository URL to add"
        git remote add origin $repoUrl
    }
}

# Test network connection to GitHub
Write-Host "Testing connection to GitHub..."
try {
    $testConnection = Test-NetConnection -ComputerName github.com -Port 443 -InformationLevel Quiet -ErrorAction SilentlyContinue
    if (-not $testConnection) {
        Write-Host "Warning: Cannot connect to GitHub. Possible reasons:"
        Write-Host "1. Internet connection issues"
        Write-Host "2. Firewall or antivirus blocking GitHub"
        Write-Host "3. Network restrictions in your region"
        Write-Host "4. Proxy settings need to be configured"
        Write-Host ""
        Write-Host "Recommended solutions:"
        Write-Host "- Check your internet connection"
        Write-Host "- Temporarily disable firewall/antivirus and try again"
        Write-Host "- Consider using a VPN service"
        Write-Host "- Configure Git proxy settings if needed"
        Write-Host "  (Example: git config --global http.proxy http://proxy:port)"
    } else {
        Write-Host "Connection to GitHub successful."
    }
} catch {
    Write-Host "Warning: Connection test skipped. Please ensure you have internet access."
    Write-Host "You can continue, but may encounter issues during push."
}

# Check current branch and create if needed
$currentBranch = git rev-parse --abbrev-ref HEAD
if ($currentBranch -eq "HEAD") {
    Write-Host "Current branch is detached, creating main branch..."
    git checkout -b main
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Failed to create main branch, trying master..."
        git checkout -b master
    }
    $currentBranch = git rev-parse --abbrev-ref HEAD
    Write-Host "Switched to branch: $currentBranch"
}

# For new repos, skip pull, for existing repos try to pull
if (-not $isNewRepo) {
    Write-Host "Pulling latest code..."
    git pull origin $currentBranch --rebase
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Warning: Pull failed, but continuing with push"
        # Don't exit, just continue
    }
}

# Add changes
Write-Host "Adding changes..."
git add .

# Get commit message
$commitMessage = Read-Host "Enter commit message (default: 'Initial commit')"
if (-not $commitMessage) { $commitMessage = "Initial commit" }

# Commit changes
git commit -m "$commitMessage"
if ($LASTEXITCODE -ne 0) {
    Write-Host "No changes to commit, skipping commit step"
}

# Push instructions
Write-Host ""
Write-Host "IMPORTANT: When pushing, you may need to enter your GitHub credentials."
Write-Host "If you use two-factor authentication, you may need to use a personal access token."
Write-Host ""
Write-Host "Pushing to GitHub..."

# For new repos, need to set upstream branch
if ($isNewRepo) {
    Write-Host "Pushing to $currentBranch branch..."
    git push -u origin $currentBranch
    if ($LASTEXITCODE -ne 0) {
        # Try alternative branch name
        $altBranch = if ($currentBranch -eq "main") { "master" } else { "main" }
        Write-Host "Failed to push to $currentBranch, trying $altBranch branch..."
        git push -u origin $altBranch
        if ($LASTEXITCODE -ne 0) {
            Write-Host ""
            Write-Host "Push failed! This could be due to:"
            Write-Host "1. Network connection issues"
            Write-Host "2. Authentication problems"
            Write-Host "3. Repository permission issues"
            Write-Host ""
            Write-Host "Please try these steps manually in the command prompt:"
            Write-Host "  1. git push -u origin $currentBranch"
            Write-Host "  OR"
            Write-Host "  1. git push -u origin $altBranch"
            Write-Host ""
            Write-Host "When prompted, enter your GitHub username and:"
            Write-Host "  - For normal accounts: your GitHub password"
            Write-Host "  - For 2FA accounts: a personal access token (create at github.com/settings/tokens)"
            Write-Host ""
            Write-Host "Check your internet connection and firewall settings if the issue persists."
        } else {
            Write-Host "Success! Project pushed to $altBranch branch."
        }
    } else {
        Write-Host "Success! Project pushed to $currentBranch branch."
    }
} else {
        # For existing repos, push to current branch
        Write-Host "Pushing to $currentBranch branch..."
        git push origin $currentBranch
        if ($LASTEXITCODE -ne 0) {
            Write-Host ""
            Write-Host "Push failed! Please try these steps manually:"
            Write-Host "1. Open Command Prompt or PowerShell"
            Write-Host "2. Navigate to your project directory: cd d:\原基础文件\桌面\wuliusuyuan-main\wuliusuyuan-main"
            Write-Host "3. Try pushing with: git push origin $currentBranch"
            Write-Host ""
            Write-Host "If you still encounter connection issues:"
            Write-Host "- Try using SSH instead of HTTPS (recommended for better reliability)"
            Write-Host "- Check your firewall and antivirus settings"
            Write-Host "- Consider using a VPN if you're in a region with GitHub restrictions"
            Write-Host "- Wait a few minutes and try again, sometimes GitHub has temporary outages"
        } else {
            Write-Host "Success! Project pushed to $currentBranch branch."
            Write-Host "You can now view your repository at: https://github.com/chenmiaohuanji/wuliusuyuan"
        }
    }

Write-Host ""
Write-Host "Script completed. Check the output above for success or error messages."