# GitHub Repository Setup Guide

## Quick Setup (Automated)

Run the PowerShell script with your credentials:

```powershell
.\scripts\create_github_repo.ps1 -GitHubUsername "YOUR_USERNAME" -PersonalAccessToken "YOUR_TOKEN"
```

### Getting a Personal Access Token

1. Go to https://github.com/settings/tokens
2. Click "Generate new token" → "Generate new token (classic)"
3. Give it a name (e.g., "Autism-Chatbot-Setup")
4. Select the `repo` scope
5. Click "Generate token"
6. Copy the token (you won't see it again!)

## Manual Setup

If you prefer to create the repository manually:

1. Go to https://github.com/new
2. Repository name: `Autism-Chatbot` (or your preferred name)
3. Description: "A full-stack RAG chatbot application for querying autism-related documents"
4. Choose Public or Private
5. **DO NOT** initialize with README, .gitignore, or license
6. Click "Create repository"

Then run these commands:

```powershell
cd "C:\Users\guruv\Downloads\Autism-Chatbot\Autism-Chatbot"
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/Autism-Chatbot.git
git push -u origin master
```

Replace `YOUR_USERNAME` with your actual GitHub username.










