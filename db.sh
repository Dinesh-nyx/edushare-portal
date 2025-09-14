#!/bin/bash

echo "🗄️ EduShare Portal Database Information"
echo "======================================"

# Check if database exists
DB_PATH="/var/www/edushare/notes_portal.db"

echo "📁 Database Location:"
echo "Path: $DB_PATH"

if [ -f "$DB_PATH" ]; then
    echo "✅ Database file exists"
    
    # Get file size
    SIZE=$(du -h "$DB_PATH" | cut -f1)
    echo "📊 Database size: $SIZE"
    
    # Get file permissions
    PERMS=$(ls -la "$DB_PATH" | awk '{print $1, $3, $4}')
    echo "🔒 Permissions: $PERMS"
    
    # Get last modified time
    MODIFIED=$(stat -c %y "$DB_PATH")
    echo "📅 Last modified: $MODIFIED"
    
else
    echo "❌ Database file not found"
    echo "The database might not be initialized yet"
fi

echo ""
echo "🔍 Database Contents:"
echo "===================="

# Check if we can access the database
if [ -f "$DB_PATH" ]; then
    echo "📋 Tables in database:"
    sudo -u www-data sqlite3 "$DB_PATH" ".tables"
    
    echo ""
    echo "👥 Users in database:"
    sudo -u www-data sqlite3 "$DB_PATH" "SELECT id, username, role, full_name FROM user;"
    
    echo ""
    echo "📚 Notes in database:"
    sudo -u www-data sqlite3 "$DB_PATH" "SELECT id, title, subject, semester, author_id FROM note;"
    
    echo ""
    echo "⭐ Ratings in database:"
    sudo -u www-data sqlite3 "$DB_PATH" "SELECT COUNT(*) as total_ratings FROM rating;"
    
else
    echo "❌ Cannot access database - file not found"
fi

echo ""
echo "🛠️ Database Management Commands:"
echo "==============================="
echo "View database: sudo -u www-data sqlite3 $DB_PATH"
echo "Backup database: sudo cp $DB_PATH /var/backups/notes_portal_backup.db"
echo "Check database integrity: sudo -u www-data sqlite3 $DB_PATH 'PRAGMA integrity_check;'"
echo ""

# Check if backup directory exists
BACKUP_DIR="/var/backups/edushare"
if [ -d "$BACKUP_DIR" ]; then
    echo "💾 Backup directory exists: $BACKUP_DIR"
    echo "Recent backups:"
    ls -la "$BACKUP_DIR" | tail -5
else
    echo "📁 Backup directory: $BACKUP_DIR (not found)"
fi

