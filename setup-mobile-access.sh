#!/bin/bash

echo "📱 Setting up mobile access for EduShare Portal..."

# Get the current IP address
IP_ADDRESS=$(hostname -I | awk '{print $1}')

echo "🔍 Your Ubuntu machine's IP address: $IP_ADDRESS"

# Update nginx configuration for external access
echo "🌐 Updating nginx configuration..."
sudo tee /etc/nginx/sites-available/edushare > /dev/null <<EOF
server {
    listen 80;
    server_name _;

    client_max_body_size 20M;
    
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    location / {
        include proxy_params;
        proxy_pass http://unix:/var/www/edushare/edushare.sock;
        
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    location /static {
        alias /var/www/edushare/static;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
EOF

# Test nginx configuration
sudo nginx -t

if [ $? -eq 0 ]; then
    # Restart nginx
    sudo systemctl restart nginx
    
    echo "✅ Mobile access configured successfully!"
    echo ""
    echo "📱 To access from your mobile device:"
    echo "   1. Connect your mobile to the same WiFi network"
    echo "   2. Open your mobile browser"
    echo "   3. Go to: http://$IP_ADDRESS"
    echo ""
    echo "🔐 Default admin credentials:"
    echo "   Username: admin"
    echo "   Password: admin123"
    echo ""
    echo "📊 Service Status:"
    sudo systemctl status edushare --no-pager -l | head -10
    echo ""
    sudo systemctl status nginx --no-pager -l | head -10
else
    echo "❌ Nginx configuration test failed!"
    echo "Please check the configuration manually."
fi
