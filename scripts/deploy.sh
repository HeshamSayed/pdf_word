#!/bin/bash

# PDF Tools Platform - Deployment Script
# This script automates the deployment process

set -e

echo "🚀 Starting PDF Tools Platform Deployment..."

# Color codes
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if .env exists
if [ ! -f .env ]; then
    echo -e "${RED}❌ Error: .env file not found${NC}"
    echo "Please create .env file from .env.example"
    exit 1
fi

# Pull latest changes
echo -e "${YELLOW}📥 Pulling latest changes...${NC}"
git pull origin pdf_word_staging

# Build frontend
echo -e "${YELLOW}🏗️  Building frontend...${NC}"
cd frontend
npm install
npm run build
cd ..

# Stop existing containers
echo -e "${YELLOW}🛑 Stopping existing containers...${NC}"
docker-compose down

# Build and start services
echo -e "${YELLOW}🐳 Building and starting Docker containers...${NC}"
docker-compose up -d --build

# Wait for database to be ready
echo -e "${YELLOW}⏳ Waiting for database...${NC}"
sleep 10

# Run migrations
echo -e "${YELLOW}📊 Running database migrations...${NC}"
docker-compose exec -T backend python manage.py migrate --noinput

# Collect static files
echo -e "${YELLOW}📁 Collecting static files...${NC}"
docker-compose exec -T backend python manage.py collectstatic --noinput

# Check services health
echo -e "${YELLOW}🏥 Checking services health...${NC}"
sleep 5

BACKEND_STATUS=$(docker-compose ps | grep backend | grep Up)
REDIS_STATUS=$(docker-compose ps | grep redis | grep Up)
DB_STATUS=$(docker-compose ps | grep db | grep Up)
CELERY_STATUS=$(docker-compose ps | grep celery_worker | grep Up)

if [ -z "$BACKEND_STATUS" ] || [ -z "$REDIS_STATUS" ] || [ -z "$DB_STATUS" ] || [ -z "$CELERY_STATUS" ]; then
    echo -e "${RED}❌ Some services failed to start${NC}"
    docker-compose ps
    exit 1
fi

echo -e "${GREEN}✅ Deployment completed successfully!${NC}"
echo ""
echo "📊 Service Status:"
docker-compose ps
echo ""
echo -e "${GREEN}🎉 PDF Tools Platform is now running!${NC}"
echo ""
echo "Access points:"
echo "- Frontend: http://localhost:3000"
echo "- Backend API: http://localhost:8000/api/v1"
echo "- Admin Panel: http://localhost:8000/admin"
echo ""
echo "To view logs: docker-compose logs -f"
