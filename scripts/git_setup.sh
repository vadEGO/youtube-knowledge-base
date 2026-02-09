#!/bin/bash
# Git setup script for YouTube Knowledge Base

cd "$(dirname "$0")/.."

echo "📦 Setting up git repository..."

# Check if already initialized
if [ -d .git ]; then
    echo "✅ Git repository already initialized"
else
    git init
    echo "✅ Git repository initialized"
fi

# Add all files
git add .

# Commit
git commit -m "Initial commit: YouTube Knowledge Base with LLM integration

- Telegram bot for YouTube video processing
- Transcript extraction and storage  
- Enhanced metadata fetching
- LLM provider selector (OpenRouter, Kimi, OpenAI, Anthropic)
- Knowledge base organization by channel/date
- SQLite database for metadata
- Docker support"

echo ""
echo "✅ Files committed!"
echo ""
echo "📋 Next steps:"
echo "1. Create a repository on GitHub/GitLab/etc."
echo "2. Add remote: git remote add origin <your-repo-url>"
echo "3. Push: git push -u origin master"
echo ""
echo "Current status:"
git status --short
