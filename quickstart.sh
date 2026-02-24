#!/bin/bash
# Quick start script for StreamHub refactored version

set -e

echo "🚀 StreamHub - Quick Start Script"
echo "=================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check dependencies
echo -e "${YELLOW}Checking dependencies...${NC}"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 not found${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python 3 found${NC}"

# Check FFmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo -e "${RED}❌ FFmpeg not found${NC}"
    echo "Install with: sudo pacman -S ffmpeg"
    exit 1
fi
echo -e "${GREEN}✓ FFmpeg found${NC}"

# Check yt-dlp
if ! command -v yt-dlp &> /dev/null; then
    echo -e "${RED}❌ yt-dlp not found${NC}"
    echo "Install with: sudo pacman -S yt-dlp"
    exit 1
fi
echo -e "${GREEN}✓ yt-dlp found${NC}"

echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}Creating .env from example...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✓ Created .env file${NC}"
    echo -e "${YELLOW}⚠️  Please edit .env with your settings!${NC}"
    echo ""
fi

# Check if youtube-uhd.json exists
if [ ! -f youtube-uhd.json ]; then
    echo -e "${YELLOW}Creating example youtube-uhd.json...${NC}"
    cat > youtube-uhd.json << EOF
[
  "https://www.youtube.com/watch?v=6BWFR_Xg7_c"
]
EOF
    echo -e "${GREEN}✓ Created youtube-uhd.json${NC}"
    echo ""
fi

# Install Python dependencies
echo -e "${YELLOW}Installing Python dependencies...${NC}"
pip install -r requirements.txt --quiet
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Validate configuration
echo -e "${YELLOW}Validating configuration...${NC}"
python3 main.py --validate-only
echo ""

# Ask what to do
echo "What would you like to do?"
echo "1) Start streaming (legacy mode)"
echo "2) Start streaming (new architecture)"
echo "3) Stream single URL (test)"
echo "4) Exit"
echo ""
read -p "Choose option [1-4]: " choice

case $choice in
    1)
        echo -e "${GREEN}Starting legacy mode...${NC}"
        python3 legacy_migrator.py
        ;;
    2)
        echo -e "${GREEN}Starting new architecture...${NC}"
        python3 main.py --config youtube-uhd.json
        ;;
    3)
        read -p "Enter YouTube URL: " url
        echo -e "${GREEN}Streaming single URL...${NC}"
        python3 -c "
from legacy_migrator import LegacyStreamMigrator
migrator = LegacyStreamMigrator()
migrator.run_single('$url')
"
        ;;
    4)
        echo "Goodbye!"
        exit 0
        ;;
    *)
        echo -e "${RED}Invalid option${NC}"
        exit 1
        ;;
esac
