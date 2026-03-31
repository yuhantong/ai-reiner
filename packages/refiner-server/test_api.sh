#!/bin/bash
# Test AI Reiner Server API

set -e

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Base URL
BASE_URL="http://localhost:7654"

echo -e "${GREEN}Testing AI Reiner Server API${NC}"
echo ""

# 1. Health Check
echo -e "${YELLOW}1. Health Check${NC}"
curl -s "${BASE_URL}/health" | python -m json.tool
echo ""

# 2. Capture a conversation
echo -e "${YELLOW}2. Capture Conversation${NC}"
CAPTURE_RESPONSE=$(curl -s -X POST "${BASE_URL}/api/v1/capture" \
  -H "Content-Type: application/json" \
  -d '{
    "source": "vscode",
    "messages": [
      {"role": "user", "content": "What is the difference between Python lists and tuples?"},
      {"role": "assistant", "content": "Lists are mutable, tuples are immutable. Lists use square brackets [], tuples use parentheses ()."}
    ],
    "context": {
      "workspace": "test-project",
      "active_file": "app.py",
      "git_branch": "main"
    },
    "type": "research",
    "topic": "Python Data Types"
  }')

echo "$CAPTURE_RESPONSE" | python -m json.tool
CAPTURE_ID=$(echo "$CAPTURE_RESPONSE" | python -c "import sys, json; print(json.load(sys.stdin)['id'])")
echo -e "${GREEN}Capture ID: $CAPTURE_ID${NC}"
echo ""

# 3. Refine the conversation
echo -e "${YELLOW}3. Refine Conversation${NC}"
echo "Note: This requires valid API keys in .env"
curl -s -X POST "${BASE_URL}/api/v1/refine" \
  -H "Content-Type: application/json" \
  -d "{\"capture_id\": \"$CAPTURE_ID\"}" | python -m json.tool || echo "Refine failed (expected if no API key)"
echo ""

# 4. Get config
echo -e "${YELLOW}4. Get Configuration${NC}"
curl -s "${BASE_URL}/api/v1/config" | python -m json.tool
echo ""

echo -e "${GREEN}Tests completed!${NC}"
