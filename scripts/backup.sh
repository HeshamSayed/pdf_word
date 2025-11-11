#!/bin/bash

# PDF Tools Platform - Backup Script
# Automates database and media file backups

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/var/backups/pdf-tools"
PROJECT_DIR="/var/www/pdf-tools"

# Create backup directory if it doesn't exist
mkdir -p $BACKUP_DIR

echo "🔄 Starting backup process..."

# Backup PostgreSQL database
echo "📊 Backing up database..."
cd $PROJECT_DIR
docker-compose exec -T db pg_dump -U postgres pdf_tools | gzip > $BACKUP_DIR/db_$DATE.sql.gz

# Backup media files (uploaded/converted files)
echo "📁 Backing up media files..."
tar -czf $BACKUP_DIR/media_$DATE.tar.gz -C $PROJECT_DIR/backend media/

# Backup environment configuration
echo "⚙️  Backing up configuration..."
cp $PROJECT_DIR/.env $BACKUP_DIR/env_$DATE.backup

# Calculate backup sizes
DB_SIZE=$(du -h $BACKUP_DIR/db_$DATE.sql.gz | cut -f1)
MEDIA_SIZE=$(du -h $BACKUP_DIR/media_$DATE.tar.gz | cut -f1)

echo "✅ Backup completed successfully!"
echo "Database backup size: $DB_SIZE"
echo "Media backup size: $MEDIA_SIZE"

# Delete backups older than 7 days
echo "🧹 Cleaning up old backups (older than 7 days)..."
find $BACKUP_DIR -name "*.sql.gz" -mtime +7 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
find $BACKUP_DIR -name "*.backup" -mtime +7 -delete

echo "✨ Backup process completed!"
