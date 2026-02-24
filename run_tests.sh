#!/bin/bash
# Test runner script for StreamHub

set -e

echo "🧪 StreamHub Test Runner"
echo "========================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo -e "${RED}❌ pytest not found${NC}"
    echo "Installing pytest..."
    pip install pytest pytest-cov pytest-mock pytest-asyncio pytest-timeout
fi

# Parse arguments
TEST_TYPE="${1:-all}"
COVERAGE="${2:-yes}"

echo -e "${BLUE}Running tests...${NC}"
echo ""

case $TEST_TYPE in
    unit)
        echo -e "${YELLOW}Running unit tests only...${NC}"
        if [ "$COVERAGE" == "yes" ]; then
            pytest -m "unit" -v --cov=. --cov-report=html --cov-report=term
        else
            pytest -m "unit" -v
        fi
        ;;
    
    integration)
        echo -e "${YELLOW}Running integration tests only...${NC}"
        if [ "$COVERAGE" == "yes" ]; then
            pytest -m "integration" -v --cov=. --cov-report=html --cov-report=term
        else
            pytest -m "integration" -v
        fi
        ;;
    
    fast)
        echo -e "${YELLOW}Running fast tests (unit + integration, no slow)...${NC}"
        if [ "$COVERAGE" == "yes" ]; then
            pytest -m "not slow" -v --cov=. --cov-report=html --cov-report=term
        else
            pytest -m "not slow" -v
        fi
        ;;
    
    all|*)
        echo -e "${YELLOW}Running all tests...${NC}"
        if [ "$COVERAGE" == "yes" ]; then
            pytest -v --cov=. --cov-report=html --cov-report=term
        else
            pytest -v
        fi
        ;;
esac

# Check if tests passed
if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}✅ All tests passed!${NC}"
    
    if [ "$COVERAGE" == "yes" ]; then
        echo ""
        echo -e "${BLUE}Coverage report generated:${NC}"
        echo "  - HTML: htmlcov/index.html"
        echo "  - Terminal: (see above)"
    fi
else
    echo ""
    echo -e "${RED}❌ Some tests failed${NC}"
    exit 1
fi

echo ""
echo "Done! 🎉"
