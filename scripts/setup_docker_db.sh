#!/bin/bash
set -e

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}Starting database setup using Docker...${NC}"

# Start container
if [ -x "$(command -v docker-compose)" ]; then
    docker-compose up -d
else
    docker compose up -d
fi

echo -e "${GREEN}Waiting for database to be ready...${NC}"
sleep 5

# Check if container is running
if [ ! "$(docker ps -q -f name=warehouse_db)" ]; then
    echo -e "${RED}Error: Database container is not running.${NC}"
    exit 1
fi

# Run SQL scripts
echo -e "${GREEN}Running schema...${NC}"
cat database/schema.sql | docker exec -i warehouse_db psql -U warehouse_user -d warehouse_management

echo -e "${GREEN}Running seed data...${NC}"
cat database/seed_data.sql | docker exec -i warehouse_db psql -U warehouse_user -d warehouse_management

echo -e "${GREEN}Running extended seed data...${NC}"
cat database/seed_data_extended.sql | docker exec -i warehouse_db psql -U warehouse_user -d warehouse_management

echo -e "${GREEN}Generating punch records...${NC}"
cat database/generate_punch_records.sql | docker exec -i warehouse_db psql -U warehouse_user -d warehouse_management

echo -e "${GREEN}Database setup complete!${NC}"
