# Basic GitHub Update Script
# This script will help you initialize and commit your project
# You may need to provide GitHub credentials when pushing

# Check if Git is installed
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Git not found. Please install Git first."
    exit 1
}

Write-Host "===== GitHub Project Upload Helper ====="

# Initialize Git if needed
if (-not (Test-Path ".git")) {
    Write-Host "Initializing Git repository..."
    git init
    
    # Configure user info
    $username = Read-Host "Enter your GitHub username"
    $email = Read-Host "Enter your GitHub email"
    git config user.name "$username"
    git config user.email "$email"
    
    # Add remote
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
        Write-Host "Warning: Cannot connect to GitHub. Please check your internet connection and firewall settings."
    } else {
        Write-Host "Connection to GitHub successful."
    }
} catch {
    Write-Host "Warning: Connection test skipped. Please ensure you have internet access."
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

# Add all files
Write-Host "Adding all files to Git..."
git add .

# Commit with message
$message = Read-Host "Enter commit message (default: 'Initial commit')"
if (-not $message) { $message = "Initial commit" }
git commit -m "$message"

# Push instructions
Write-Host ""
Write-Host "IMPORTANT: When pushing, you may need to enter your GitHub credentials."
Write-Host "If you use two-factor authentication, you may need to use a personal access token."
Write-Host ""
Write-Host "Pushing to GitHub..."

# Try both branches and show helpful error messages
Write-Host "Pushing to main branch..."
git push -u origin main
if ($LASTEXITCODE -ne 0) {
    Write-Host "Main branch push failed, trying master branch..."
    git push -u origin master
    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host "Push failed! This is often due to authentication issues or branch name mismatch."
        Write-Host "Please try these steps manually in the command prompt:"
        Write-Host "  1. git push -u origin main"
        Write-Host "  OR"
        Write-Host "  1. git push -u origin master"
        Write-Host ""
        Write-Host "When prompted, enter your GitHub username and:"
        Write-Host "  - For normal accounts: your GitHub password"
        Write-Host "  - For 2FA accounts: a personal access token (create at github.com/settings/tokens)"
    }
}

Write-Host ""
Write-Host "Script completed. Check the output above for success or error messages."