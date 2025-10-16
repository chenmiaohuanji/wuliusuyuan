# Simple GitHub Update Script

# Check if Git is installed
$gitInstalled = Get-Command git -ErrorAction SilentlyContinue
if (-not $gitInstalled) {
    Write-Host "Error: Git not found. Please install Git first."
    exit 1
}

# Get current directory
$currentDir = Get-Location
Write-Host "Current directory: $currentDir"

# Check Git repository
if (-not (Test-Path (Join-Path $currentDir ".git"))) {
    Write-Host "Initializing Git repository..."
    git init
    if ($LASTEXITCODE -ne 0) { Write-Host "Initialization failed"; exit 1 }
    
    # Configure user info
    $username = Read-Host "Enter your GitHub username"
    $email = Read-Host "Enter your GitHub email"
    git config user.name "$username"
    git config user.email "$email"
    
    # Add remote repository
    $repoUrl = Read-Host "Enter GitHub repository URL"
    git remote add origin $repoUrl
}

# Pull latest code
Write-Host "Pulling latest code..."
git pull origin master --rebase 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Trying to pull main branch..."
    git pull origin main --rebase 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Pull failed, please resolve conflicts manually"
        exit 1
    }
}

# Add changes
Write-Host "Adding changes..."
git add .

# Get commit message
$commitMessage = Read-Host "Enter commit message (default: 'Update project files')"
if (-not $commitMessage) { $commitMessage = "Update project files" }

# Commit changes
git commit -m "$commitMessage"
if ($LASTEXITCODE -ne 0) { Write-Host "Commit failed"; exit 1 }

# Push changes
Write-Host "Pushing changes..."
git push origin master 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Trying to push to main branch..."
    git push origin main 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Push failed, please check permissions"
        exit 1
    }
}

Write-Host "Success! Project has been updated and pushed to GitHub."