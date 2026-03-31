#!/bin/bash
# AI Reiner Server - Start Script

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check if conda environment is activated
if [[ -z "${CONDA_DEFAULT_ENV}" ]]; then
    echo -e "${YELLOW}Warning: Conda environment not activated${NC}"
    echo "Please run: conda activate ai-reiner"
    exit 1
fi

echo -e "${GREEN}Starting AI Reiner Server...${NC}"
echo ""

# Change to script directory
cd "$(dirname "$0")"

# Check if .env exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}Warning: .env file not found${NC}"
    echo "Creating from .env.example..."
    cp ../../.env.example .env
    echo "Please edit .env and add your API keys"
    exit 1
fi

# Run the server
cd src && python main.py
