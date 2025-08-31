#!/bin/bash
# Drive2iCloud Development Script
# Usage: ./dev.sh [command]

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to activate venv
activate_venv() {
    if [ ! -d "venv" ]; then
        echo -e "${RED}Error: Virtual environment not found. Run 'python3 -m venv venv' first.${NC}"
        exit 1
    fi
    source venv/bin/activate
}

# Function to show usage
show_usage() {
    echo -e "${BLUE}Drive2iCloud Development Script${NC}"
    echo ""
    echo "Usage: $0 [command]"
    echo ""
    echo "Commands:"
    echo "  run         - Run the application"
    echo "  install     - Install dependencies"
    echo "  clean       - Clean cache files"
    echo "  shell       - Start Python shell"
    echo "  demo        - Run theme demo"
    echo "  test        - Run tests"
    echo "  lint        - Run linter"
    echo "  format      - Format code"
    echo "  help        - Show this help"
    echo ""
    echo "Examples:"
    echo "  $0 run"
    echo "  $0 install"
    echo "  $0 demo"
}

# Main script logic
case "${1:-help}" in
    "run")
        echo -e "${GREEN}Starting Drive2iCloud...${NC}"
        activate_venv
        python -m drive2icloud
        ;;
    "install")
        echo -e "${GREEN}Installing dependencies...${NC}"
        activate_venv
        pip install -r requirements.txt
        ;;
    "clean")
        echo -e "${GREEN}Cleaning cache files...${NC}"
        find . -type d -name "__pycache__" -exec rm -rf {} +
        find . -type f -name "*.pyc" -delete
        find . -type f -name "*.pyo" -delete
        find . -type f -name "*.pyd" -delete
        find . -type d -name "*.egg-info" -exec rm -rf {} +
        find . -type d -name ".pytest_cache" -exec rm -rf {} +
        find . -type d -name ".coverage" -exec rm -rf {} +
        echo -e "${GREEN}Clean complete!${NC}"
        ;;
    "shell")
        echo -e "${GREEN}Starting Python shell...${NC}"
        activate_venv
        python
        ;;
    "demo")
        echo -e "${GREEN}Running theme demo...${NC}"
        activate_venv
        python theme_demo.py
        ;;
    "test")
        echo -e "${GREEN}Running tests...${NC}"
        activate_venv
        python -m pytest
        ;;
    "lint")
        echo -e "${GREEN}Running linter...${NC}"
        activate_venv
        python -m flake8 drive2icloud
        ;;
    "format")
        echo -e "${GREEN}Formatting code...${NC}"
        activate_venv
        python -m black drive2icloud
        python -m isort drive2icloud
        ;;
    "help"|*)
        show_usage
        ;;
esac
