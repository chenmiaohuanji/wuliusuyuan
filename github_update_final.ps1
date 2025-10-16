# Final GitHub Update Script

# Check if Git is installed
$gitInstalled = Get-Command git -ErrorAction SilentlyContinue
if (-not $gitInstalled) {
    Write-Host "Error: Git not found. Please install Git first."
    exit 1
}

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
    # Check if remote exists
    $remoteExists = git remote | Select-String -Pattern "origin"
    if (-not $remoteExists) {
        $repoUrl = Read-Host "Enter GitHub repository URL"
        git remote add origin $repoUrl
    }
}

# For new repos, skip pull, for existing repos try to pull
if (-not $isNewRepo) {
    Write-Host "Pulling latest code..."
    git pull origin main --rebase 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Trying to pull master branch..."
        git pull origin master --rebase 2>$null
        if ($LASTEXITCODE -ne 0) {
            Write-Host "Warning: Pull failed, but continuing with push"
            # Don't exit, just continue
        }
    }
}

# Add changes
Write-Host "Adding changes..."
git add .

# Get commit message
$commitMessage = Read-Host "Enter commit message (default: 'Initial commit')"
if (-not $commitMessage) { $commitMessage = "Initial commit" }

# Commit changes
git commit -m "$commitMessage" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "No changes to commit, skipping commit step"
}

# Push changes
Write-Host "Pushing changes..."

# For new repos, need to set upstream branch
if ($isNewRepo) {
    git push -u origin main 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Trying to push to master branch..."
        git push -u origin master 2>$null
        if ($LASTEXITCODE -ne 0) {
            Write-Host "Push failed! Please check your GitHub repository permissions."
            exit 1
        }
    }
} else {
    # For existing repos, try both branches
    git push origin main 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Trying to push to master branch..."
        git push origin master 2>$null
        if ($LASTEXITCODE -ne 0) {
            Write-Host "Push failed! Please check your GitHub repository permissions."
            exit 1
        }
    }
}

Write-Host "Success! Project has been updated and pushed to GitHub."