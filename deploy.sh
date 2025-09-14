#!/bin/bash

# EduShare Portal Deployment Script for Ubuntu
# This script sets up the complete environment for the Notes Sharing Portal

echo "🚀 Starting EduShare Portal Deployment..."

# Update system packages
echo "📦 Updating system packages..."
sudo apt update && sudo apt upgrade -y

# Install Python 3 and pip
echo "🐍 Installing Python 3 and pip..."
sudo apt install python3 python3-pip python3-venv -y

# Install nginx
echo "🌐 Installing nginx..."
sudo apt install nginx -y

# Create application directory
echo "📁 Creating application directory..."
sudo mkdir -p /var/www/edushare
sudo mkdir -p /var/www/notes
sudo chown -R www-data:www-data /var/www/edushare
sudo chown -R www-data:www-data /var/www/notes
sudo chmod -R 755 /var/www/edushare
sudo chmod -R 755 /var/www/notes

# Copy application files
echo "📋 Copying application files..."
sudo cp -r . /var/www/edushare/
sudo chown -R www-data:www-data /var/www/edushare

# Create virtual environment
echo "🔧 Setting up Python virtual environment..."
cd /var/www/edushare
sudo -u www-data python3 -m venv venv
sudo -u www-data ./venv/bin/pip install --upgrade pip
sudo -u www-data ./venv/bin/pip install -r requirements.txt

# Create systemd service file
echo "⚙️ Creating systemd service..."
sudo tee /etc/systemd/system/edushare.service > /dev/null <<EOF
[Unit]
Description=EduShare Portal Flask Application
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/edushare
Environment="PATH=/var/www/edushare/venv/bin"
ExecStart=/var/www/edushare/venv/bin/gunicorn --workers 3 --bind unix:/var/www/edushare/edushare.sock -m 007 app:app

[Install]
WantedBy=multi-user.target
EOF

# Create nginx configuration
echo "🌐 Configuring nginx..."
sudo tee /etc/nginx/sites-available/edushare > /dev/null <<EOF
server {
    listen 80;
    server_name localhost;

    location / {
        include proxy_params;
        proxy_pass http://unix:/var/www/edushare/edushare.sock;
    }

    location /static {
        alias /var/www/edushare/static;
    }

    client_max_body_size 20M;
}
EOF

# Enable nginx site
sudo ln -sf /etc/nginx/sites-available/edushare /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Test nginx configuration
sudo nginx -t

# Start and enable services
echo "🚀 Starting services..."
sudo systemctl daemon-reload
sudo systemctl start edushare
sudo systemctl enable edushare
sudo systemctl restart nginx
sudo systemctl enable nginx

# Create database and initialize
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

# Set up log rotation
echo "📝 Setting up log rotation..."
sudo tee /etc/logrotate.d/edushare > /dev/null <<EOF
/var/www/edushare/*.log {
    daily
    missingok
    rotate 52
    compress
    delaycompress
    notifempty
    create 644 www-data www-data
}
EOF

# Create backup script
echo "💾 Creating backup script..."
sudo tee /usr/local/bin/backup-edushare.sh > /dev/null <<EOF
#!/bin/bash
BACKUP_DIR="/var/backups/edushare"
DATE=\$(date +%Y%m%d_%H%M%S)

mkdir -p \$BACKUP_DIR

# Backup database
cp /var/www/edushare/notes_portal.db \$BACKUP_DIR/notes_portal_\$DATE.db

# Backup uploaded files
tar -czf \$BACKUP_DIR/notes_\$DATE.tar.gz /var/www/notes/

# Keep only last 7 days of backups
find \$BACKUP_DIR -name "*.db" -mtime +7 -delete
find \$BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete

echo "Backup completed: \$DATE"
EOF

sudo chmod +x /usr/local/bin/backup-edushare.sh

# Add backup to crontab
echo "⏰ Setting up automated backups..."
(crontab -l 2>/dev/null; echo "0 2 * * * /usr/local/bin/backup-edushare.sh") | crontab -

# Display status
echo "✅ Deployment completed!"
echo ""
echo "📊 Service Status:"
sudo systemctl status edushare --no-pager -l
echo ""
echo "🌐 Nginx Status:"
sudo systemctl status nginx --no-pager -l
echo ""
echo "🔗 Access your application at: http://localhost"
echo ""
echo "👤 Default admin credentials:"
echo "   Username: admin"
echo "   Password: admin123"
echo ""
echo "📁 Application files: /var/www/edushare"
echo "📁 Uploaded notes: /var/www/notes"
echo "📝 Logs: /var/log/nginx/error.log"
echo ""
echo "🛠️ Useful commands:"
echo "   sudo systemctl restart edushare  # Restart application"
echo "   sudo systemctl restart nginx     # Restart web server"
echo "   sudo journalctl -u edushare -f   # View application logs"
echo ""
echo "🎉 EduShare Portal is now running!"
