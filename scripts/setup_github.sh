#!/bin/bash
# GitHub setup script for YouTube Knowledge Base

cd "$(dirname "$0")/.."

echo "🔐 GitHub Repository Setup"
echo "=========================="
echo ""

# Check if remote already exists
if git remote get-url origin 2>/dev/null; then
    echo "✅ Remote 'origin' already configured:"
    git remote -v
    echo ""
    read -p "Do you want to change it? (y/n): " change_remote
    if [ "$change_remote" != "y" ]; then
        echo "Keeping existing remote."
        exit 0
    fi
    git remote remove origin
fi

echo "To push to GitHub, you need:"
echo "1. A GitHub repository (create at https://github.com/new)"
echo "2. Authentication (Personal Access Token or SSH key)"
echo ""

read -p "Enter your GitHub repository URL (e.g., https://github.com/username/repo.git): " repo_url

if [ -z "$repo_url" ]; then
    echo "❌ Repository URL is required!"
    exit 1
fi

# Add remote
git remote add origin "$repo_url"

echo ""
echo "✅ Remote added: $repo_url"
echo ""

# Check authentication method
echo "Choose authentication method:"
echo "1. HTTPS with Personal Access Token (recommended)"
echo "2. SSH (if you have SSH keys set up)"
read -p "Enter choice (1 or 2): " auth_method

if [ "$auth_method" == "1" ]; then
    echo ""
    echo "📝 For HTTPS authentication:"
    echo "1. Create a Personal Access Token at: https://github.com/settings/tokens"
    echo "2. Select 'repo' scope"
    echo "3. Copy the token"
    echo ""
    echo "When you run 'git push', you'll be prompted for:"
    echo "  Username: your GitHub username"
    echo "  Password: paste your Personal Access Token (not your GitHub password)"
    echo ""
elif [ "$auth_method" == "2" ]; then
    # Check if SSH key exists
    if [ -f ~/.ssh/id_rsa.pub ] || [ -f ~/.ssh/id_ed25519.pub ]; then
        echo ""
        echo "✅ SSH key found!"
        echo "Make sure it's added to your GitHub account:"
        echo "https://github.com/settings/keys"
        echo ""
        # Update remote to use SSH
        repo_url_ssh=$(echo "$repo_url" | sed 's|https://github.com/|git@github.com:|')
        git remote set-url origin "$repo_url_ssh"
        echo "✅ Updated remote to use SSH: $repo_url_ssh"
    else
        echo ""
        echo "⚠️  No SSH key found. Generating one..."
        echo "Run this command to generate an SSH key:"
        echo "  ssh-keygen -t ed25519 -C \"your_email@example.com\""
        echo ""
        echo "Then add it to GitHub: https://github.com/settings/keys"
        echo ""
    fi
fi

echo ""
echo "📋 Next steps:"
echo "1. Make sure your repository exists on GitHub"
echo "2. Run: git push -u origin master"
echo ""
echo "If your default branch is 'main' instead of 'master':"
echo "  git branch -M main"
echo "  git push -u origin main"
echo ""
