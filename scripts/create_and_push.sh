#!/bin/bash
# Create GitHub repository and push

cd "$(dirname "$0")/.."

echo "🚀 Creating GitHub repository and pushing code..."
echo ""

# Check if GitHub CLI is available
if command -v gh &> /dev/null; then
    echo "✅ GitHub CLI found!"
    echo "Creating repository: youtube-knowledge-base"
    
    # Check if already authenticated
    if gh auth status &> /dev/null; then
        echo "✅ GitHub CLI authenticated"
        
        # Create repo and push
        gh repo create youtube-knowledge-base --public --source=. --remote=origin --push
        
        if [ $? -eq 0 ]; then
            echo ""
            echo "✅ Successfully created and pushed to GitHub!"
            echo "Repository: https://github.com/vadEGO/youtube-knowledge-base"
        else
            echo ""
            echo "⚠️  Repository might already exist or there was an error."
            echo "Trying to push to existing remote..."
            git push -u origin master
        fi
    else
        echo "⚠️  GitHub CLI not authenticated. Please run: gh auth login"
        echo ""
        echo "Or create the repository manually at:"
        echo "https://github.com/new"
        echo ""
        echo "Then run: git push -u origin master"
    fi
else
    echo "⚠️  GitHub CLI not installed."
    echo ""
    echo "Please create the repository manually:"
    echo "1. Go to: https://github.com/new"
    echo "2. Repository name: youtube-knowledge-base"
    echo "3. Make it Public (or Private)"
    echo "4. DO NOT initialize with README, .gitignore, or license"
    echo "5. Click 'Create repository'"
    echo ""
    echo "Then run this command to push:"
    echo "  git push -u origin master"
    echo ""
    echo "When prompted:"
    echo "  Username: vadEGO"
    echo "  Password: [Use a Personal Access Token from https://github.com/settings/tokens]"
fi
