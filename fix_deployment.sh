#!/bin/bash

# Quick fix script for the Flask deployment issue
echo "🔧 Fixing Flask deployment issue..."

# Stop the service
sudo systemctl stop edushare

# Copy the fixed app.py to the server
echo "📝 Updating application files..."
sudo cp app.py /var/www/edushare/

# Set proper permissions
sudo chown www-data:www-data /var/www/edushare/app.py

# Initialize database properly
echo "🗄️ Initializing database..."
cd /var/www/edushare
sudo -u www-data ./venv/bin/python3 -c "
from app import app, db, User
from werkzeug.security import generate_password_hash
with app.app_context():
    db.create_all()
    # Create default admin user if it doesn't exist
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@edushare.com',
            password_hash=generate_password_hash('admin123'),
            full_name='System Administrator',
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
        print('Default admin user created: username=admin, password=admin123')
    print('Database initialized successfully!')
"

# Start the service
echo "🚀 Starting service..."
sudo systemctl start edushare

# Check status
echo "📊 Service Status:"
sudo systemctl status edushare --no-pager -l

echo "✅ Fix completed! The application should now be running."
echo "🌐 Access your application at: http://localhost"
echo "👤 Default admin credentials: username=admin, password=admin123"

