# Pushing to GitHub

## Quick Setup Guide

### Option 1: Using GitHub CLI (Easiest)

If you have GitHub CLI installed:
```bash
gh repo create youtube-knowledge-base --public --source=. --remote=origin --push
```

### Option 2: Manual Setup with HTTPS

1. **Create a repository on GitHub:**
   - Go to https://github.com/new
   - Name it (e.g., `youtube-knowledge-base`)
   - Don't initialize with README (we already have one)
   - Click "Create repository"

2. **Add remote and push:**
   ```bash
   # Add your repository as remote
   git remote add origin https://github.com/YOUR_USERNAME/youtube-knowledge-base.git
   
   # Push to GitHub
   git push -u origin master
   ```

3. **Authentication:**
   - When prompted for username: enter your GitHub username
   - When prompted for password: use a **Personal Access Token** (not your password)
   - Create token at: https://github.com/settings/tokens
   - Select `repo` scope

### Option 3: Using SSH

1. **Check if you have SSH keys:**
   ```bash
   ls -la ~/.ssh/id_*.pub
   ```

2. **If no SSH key, generate one:**
   ```bash
   ssh-keygen -t ed25519 -C "your_email@example.com"
   ```

3. **Add SSH key to GitHub:**
   ```bash
   # Copy your public key
   cat ~/.ssh/id_ed25519.pub
   # Or for RSA:
   cat ~/.ssh/id_rsa.pub
   ```
   - Go to https://github.com/settings/keys
   - Click "New SSH key"
   - Paste your public key

4. **Add remote with SSH URL:**
   ```bash
   git remote add origin git@github.com:YOUR_USERNAME/youtube-knowledge-base.git
   git push -u origin master
   ```

## Interactive Setup Script

Run the interactive setup script:
```bash
bash scripts/setup_github.sh
```

This will guide you through the process step by step.
