#!/bin/bash

# Production deployment script

set -e

echo "🚀 Deploying HelpDesk360 to Production"

# Pull latest code
git pull origin main

# Backup database
./setup.sh backup

# Build services
docker-compose -f docker-compose.prod.yml build --no-cache

# Stop old containers
docker-compose -f docker-compose.prod.yml down

# Start new containers
docker-compose -f docker-compose.prod.yml up -d

# Run migrations
docker-compose -f docker-compose.prod.yml exec -T backend alembic upgrade head

# Health check
sleep 10
curl -f http://localhost:8000/health || exit 1

echo "✅ Deployment complete!"
