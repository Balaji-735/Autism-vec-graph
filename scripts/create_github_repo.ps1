# Script to create a new GitHub repository and push the project
param(
    [Parameter(Mandatory=$true)]
    [string]$GitHubUsername,
    
    [Parameter(Mandatory=$true)]
    [string]$PersonalAccessToken,
    
    [Parameter(Mandatory=$false)]
    [string]$RepoName = "Autism-Chatbot",
    
    [Parameter(Mandatory=$false)]
    [string]$Description = "A full-stack RAG chatbot application for querying autism-related documents",
    
    [Parameter(Mandatory=$false)]
    [switch]$Private = $false
)

$ErrorActionPreference = "Stop"

Write-Host "Creating GitHub repository: $RepoName" -ForegroundColor Green

# Create repository via GitHub API
$repoData = @{
    name = $RepoName
    description = $Description
    private = $Private
} | ConvertTo-Json

$headers = @{
    "Authorization" = "token $PersonalAccessToken"
    "Accept" = "application/vnd.github.v3+json"
    "User-Agent" = "PowerShell"
}

try {
    $response = Invoke-RestMethod -Uri "https://api.github.com/user/repos" `
        -Method Post `
        -Headers $headers `
        -Body $repoData `
        -ContentType "application/json"
    
    Write-Host "Repository created successfully!" -ForegroundColor Green
    Write-Host "Repository URL: $($response.html_url)" -ForegroundColor Cyan
    
    # Change to project directory
    $projectRoot = Split-Path -Parent $PSScriptRoot
    Set-Location $projectRoot
    
    # Remove old remote if it exists
    $oldRemote = git remote get-url origin 2>$null
    if ($oldRemote) {
        Write-Host "Removing old remote: $oldRemote" -ForegroundColor Yellow
        git remote remove origin
    }
    
    # Add new remote
    $repoUrl = $response.clone_url
    Write-Host "Adding new remote: $repoUrl" -ForegroundColor Green
    git remote add origin $repoUrl
    
    # Push to new repository
    Write-Host "Pushing to GitHub..." -ForegroundColor Green
    git push -u origin master
    
    Write-Host "`nSuccess! Your project has been pushed to GitHub." -ForegroundColor Green
    Write-Host "Repository: $($response.html_url)" -ForegroundColor Cyan
    
} catch {
    Write-Host "Error: $_" -ForegroundColor Red
    Write-Host "`nMake sure you have:" -ForegroundColor Yellow
    Write-Host "1. A valid GitHub Personal Access Token with 'repo' scope" -ForegroundColor Yellow
    Write-Host "2. The correct GitHub username" -ForegroundColor Yellow
    exit 1
}










