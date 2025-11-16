#!/bin/bash

# Warehouse Management System - Database Setup Script
# This script sets up the PostgreSQL database and populates it with data

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Default database configuration
DB_NAME="warehouse_management"
DB_USER="warehouse_user"
DB_PASSWORD="warehouse_pass123"
DB_HOST="localhost"
DB_PORT="5432"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Warehouse Management System Setup${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo -e "${RED}Error: PostgreSQL is not installed.${NC}"
    echo "Please install PostgreSQL first:"
    echo "  Ubuntu/Debian: sudo apt-get install postgresql postgresql-contrib"
    echo "  MacOS: brew install postgresql"
    echo "  Fedora: sudo dnf install postgresql postgresql-server"
    exit 1
fi

echo -e "${YELLOW}Using configuration:${NC}"
echo "  Database: $DB_NAME"
echo "  User: $DB_USER"
echo "  Host: $DB_HOST"
echo "  Port: $DB_PORT"
echo ""

# Create database and user (run as postgres user)
echo -e "${YELLOW}Creating database and user...${NC}"
sudo -u postgres psql -c "CREATE DATABASE $DB_NAME;" 2>/dev/null || echo "Database may already exist"
sudo -u postgres psql -c "CREATE USER $DB_USER WITH PASSWORD '$DB_PASSWORD';" 2>/dev/null || echo "User may already exist"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;"
sudo -u postgres psql -d $DB_NAME -c "GRANT ALL ON SCHEMA public TO $DB_USER;"

echo -e "${GREEN}✓ Database and user created${NC}"
echo ""

# Run schema creation
echo -e "${YELLOW}Creating database schema...${NC}"
PGPASSWORD=$DB_PASSWORD psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -f database/schema.sql

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Schema created successfully${NC}"
else
    echo -e "${RED}✗ Error creating schema${NC}"
    exit 1
fi
echo ""

# Populate with seed data
echo -e "${YELLOW}Populating database with basic sample data...${NC}"
PGPASSWORD=$DB_PASSWORD psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -f database/seed_data.sql

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Basic data loaded successfully${NC}"
else
    echo -e "${RED}✗ Error populating database${NC}"
    exit 1
fi
echo ""

# Ask if user wants extended production-scale data
echo -e "${YELLOW}Load production-scale data? (173 employees, 36 stores, 15 sites)${NC}"
echo "This will add significantly more data for a realistic production environment."
read -p "Load extended data? (y/n): " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}Loading extended employee and store data...${NC}"
    PGPASSWORD=$DB_PASSWORD psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -f database/seed_data_extended.sql

    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Extended data loaded successfully${NC}"
    else
        echo -e "${RED}✗ Error loading extended data${NC}"
        exit 1
    fi
    echo ""

    echo -e "${YELLOW}Generating 90 days of punch records (this may take 1-2 minutes)...${NC}"
    PGPASSWORD=$DB_PASSWORD psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -f database/generate_punch_records.sql

    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Punch records generated successfully${NC}"
    else
        echo -e "${RED}✗ Error generating punch records${NC}"
        exit 1
    fi
    echo ""
fi

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Setup Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Database connection details:"
echo "  Host: $DB_HOST"
echo "  Port: $DB_PORT"
echo "  Database: $DB_NAME"
echo "  Username: $DB_USER"
echo "  Password: $DB_PASSWORD"
echo ""
echo "Connection string:"
echo "  postgresql://$DB_USER:$DB_PASSWORD@$DB_HOST:$DB_PORT/$DB_NAME"
echo ""
echo -e "${YELLOW}Quick start commands:${NC}"
echo "  Connect to database:"
echo "    PGPASSWORD=$DB_PASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME"
echo ""
echo "  Sample queries:"
echo "    SELECT * FROM v_active_employees LIMIT 10;"
echo "    SELECT * FROM v_daily_attendance WHERE punch_date = CURRENT_DATE;"
echo "    SELECT site_name, COUNT(*) FROM employees e JOIN sites s ON e.site_id = s.site_id GROUP BY site_name;"
