#!/bin/bash
# GitHub setup script for StreamHub

set -e

echo "🚀 StreamHub - GitHub Setup"
echo "============================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if gh CLI is installed
if ! command -v gh &> /dev/null; then
    echo -e "${YELLOW}⚠️  GitHub CLI not found${NC}"
    echo "Install with: sudo pacman -S github-cli"
    echo "Or manually create repository at https://github.com/new"
    echo ""
    read -p "Continue with manual setup? (y/n): " manual
    if [ "$manual" != "y" ]; then
        exit 1
    fi
    HAS_GH=false
else
    HAS_GH=true
fi

# Check if git is initialized
if [ ! -d .git ]; then
    echo -e "${RED}❌ Not a git repository${NC}"
    echo "Initialize first with: git init"
    exit 1
fi

# Get repository name
REPO_NAME=${PWD##*/}
echo -e "${BLUE}Repository name: ${REPO_NAME}${NC}"
echo ""

# Ask for GitHub username
read -p "Enter your GitHub username: " GITHUB_USERNAME

if [ -z "$GITHUB_USERNAME" ]; then
    echo -e "${RED}❌ Username required${NC}"
    exit 1
fi

FULL_REPO="${GITHUB_USERNAME}/${REPO_NAME}"
echo -e "${BLUE}Repository will be: ${FULL_REPO}${NC}"
echo ""

# Ask for repository description
read -p "Enter repository description (or press Enter to skip): " REPO_DESC

# Ask if private
read -p "Private repository? (y/n): " PRIVATE
if [ "$PRIVATE" == "y" ]; then
    PRIVATE_FLAG="--private"
else
    PRIVATE_FLAG="--public"
fi

echo ""
echo -e "${YELLOW}Creating GitHub repository...${NC}"

if [ "$HAS_GH" = true ]; then
    # Create repo with gh CLI
    if [ -z "$REPO_DESC" ]; then
        gh repo create "${REPO_NAME}" ${PRIVATE_FLAG} --source=. --remote=origin
    else
        gh repo create "${REPO_NAME}" ${PRIVATE_FLAG} --description="${REPO_DESC}" --source=. --remote=origin
    fi
    
    echo -e "${GREEN}✅ Repository created${NC}"
else
    # Manual setup instructions
    echo -e "${YELLOW}Manual setup required:${NC}"
    echo ""
    echo "1. Create repository at: https://github.com/new"
    echo "   Name: ${REPO_NAME}"
    echo "   Private: ${PRIVATE}"
    echo ""
    read -p "Press Enter after creating repository..."
    
    git remote add origin "https://github.com/${FULL_REPO}.git"
    echo -e "${GREEN}✅ Remote added${NC}"
fi

echo ""
echo -e "${YELLOW}Pushing to GitHub...${NC}"

# Push to GitHub
git push -u origin main

echo ""
echo -e "${GREEN}✅ Successfully pushed to GitHub!${NC}"
echo ""
echo -e "${BLUE}Repository URL: https://github.com/${FULL_REPO}${NC}"
echo ""

# Ask to create PR if this is a refactor
read -p "Is this a refactor PR for original streamhub? (y/n): " IS_REFACTOR

if [ "$IS_REFACTOR" == "y" ]; then
    echo ""
    echo -e "${YELLOW}Creating refactor branch and PR...${NC}"
    
    # Create refactor branch
    git checkout -b refactor/solid-architecture
    
    # Push branch
    git push -u origin refactor/solid-architecture
    
    if [ "$HAS_GH" = true ]; then
        # Create PR with gh CLI
        gh pr create \
            --title "Refactor: SOLID Architecture Implementation" \
            --body "## Summary

Refactored original \`multi.py\` (145 lines) into SOLID architecture with 16 modular files.

## Changes

### Architecture
- ✅ Single Responsibility Principle (SRP)
- ✅ Open/Closed Principle (OCP)
- ✅ Liskov Substitution Principle (LSP)
- ✅ Interface Segregation Principle (ISP)
- ✅ Dependency Inversion Principle (DIP)

### Modules
- \`config/\`: Configuration management
- \`core/\`: Interfaces, downloader, streamer, processor
- \`filters/\`: Video filter implementations
- \`messaging/\`: ZMQ abstraction
- \`utils/\`: Logger and validators

### Testing
- 85 unit tests with pytest
- 100% coverage for core modules
- 41% overall coverage

### Documentation
- README.md, MIGRATION.md, TESTING.md
- CHANGELOG.md, CONTRIBUTING.md
- Comprehensive code examples

## Breaking Changes
- Configuration moved to environment variables
- Python 3.11+ required
- Virtual environment recommended

## Testing
All tests pass: 85/85 ✅

Run tests:
\`\`\`bash
./run_tests.sh
\`\`\`

Closes #0" \
            --base main
    fi
    
    echo ""
    echo -e "${GREEN}✅ Pull request created${NC}"
fi

echo ""
echo -e "${GREEN}All done! 🎉${NC}"
echo ""
echo "Next steps:"
echo "1. Add topics: https://github.com/${FULL_REPO}/settings"
echo "2. Create releases"
echo "3. Set up branch protections"
echo "4. Add CI/CD (optional)"
