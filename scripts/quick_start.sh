#!/bin/bash

# Quick Start Script for Warehouse Management CrewAI System

# Color codes
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Warehouse CrewAI Quick Start${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Check Python version
echo -e "${YELLOW}Checking Python version...${NC}"
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate

# Install requirements
echo -e "${YELLOW}Installing dependencies...${NC}"
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Dependencies installed${NC}"
else
    echo -e "${RED}✗ Error installing dependencies${NC}"
    exit 1
fi

# Check for .env file
echo ""
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}No .env file found. Creating from template...${NC}"
    cp .env.example .env
    echo -e "${YELLOW}⚠ Please edit .env and add your OpenAI API key${NC}"
    echo -e "${YELLOW}⚠ Then run: python warehouse_crew.py${NC}"
    exit 0
else
    echo -e "${GREEN}✓ .env file exists${NC}"
fi

# Check if OpenAI API key is set
if grep -q "your_openai_api_key_here" .env; then
    echo -e "${YELLOW}⚠ OpenAI API key not configured in .env${NC}"
    echo -e "${YELLOW}⚠ Please edit .env and add your API key before running${NC}"
    exit 0
fi

# Check database connection
echo -e "${YELLOW}Testing database connection...${NC}"
python3 -c "
from src.tools.database_tools import db_manager
try:
    conn = db_manager.get_connection()
    print('✓ Database connection successful')
except Exception as e:
    print(f'✗ Database connection failed: {e}')
    exit(1)
" 2>&1

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Database is accessible${NC}"
else
    echo -e "${RED}✗ Cannot connect to database${NC}"
    echo -e "${YELLOW}Please ensure PostgreSQL is running and database is set up:${NC}"
    echo -e "  ./setup_database.sh"
    exit 1
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Setup Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${YELLOW}Quick Commands:${NC}"
echo ""
echo "1. Start interactive chat:"
echo "   python warehouse_crew.py"
echo ""
echo "2. Run example queries:"
echo "   python examples/simple_queries.py --examples"
echo ""
echo "3. Ask a specific question:"
echo "   python examples/simple_queries.py --query 'How many employees?'"
echo ""
echo -e "${GREEN}Ready to use! Run any command above to get started.${NC}"
