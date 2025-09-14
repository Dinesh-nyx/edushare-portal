#!/bin/bash

echo "🔍 Troubleshooting mobile access for EduShare Portal..."
echo "=================================================="

# Get IP address
echo "📡 Network Information:"
echo "IP Address: $(hostname -I | awk '{print $1}')"
echo ""

# Check if services are running
echo "🔧 Service Status:"
echo "EduShare Service:"
sudo systemctl is-active edushare
echo "Nginx Service:"
sudo systemctl is-active nginx
echo ""

# Check if port 80 is listening
echo "🌐 Port 80 Status:"
sudo netstat -tlnp | grep :80
echo ""

# Check firewall
echo "🔥 Firewall Status:"
sudo ufw status verbose
echo ""

# Test local access
echo "🧪 Testing local access:"
if curl -s http://localhost > /dev/null; then
    echo "✅ Local access works"
else
    echo "❌ Local access failed"
fi
echo ""

# Get the IP address for testing
IP_ADDRESS=$(hostname -I | awk '{print $1}')
echo "📱 Mobile Access Information:"
echo "Your IP Address: $IP_ADDRESS"
echo "Mobile URL: http://$IP_ADDRESS"
echo ""

# Test IP access
echo "🧪 Testing IP access:"
if curl -s http://$IP_ADDRESS > /dev/null; then
    echo "✅ IP access works"
else
    echo "❌ IP access failed"
fi
echo ""

# Check nginx configuration
echo "⚙️ Nginx Configuration Test:"
sudo nginx -t
echo ""

# Show recent logs
echo "📝 Recent Application Logs:"
sudo journalctl -u edushare --no-pager -l -n 10
echo ""

echo "🔧 If mobile access is still not working, try these fixes:"
echo "1. Make sure your mobile is on the same WiFi network"
echo "2. Try disabling firewall temporarily: sudo ufw disable"
echo "3. Check if your router blocks device-to-device communication"
echo "4. Try using a different port (like 8080)"
echo ""
echo "📱 Mobile Access URL: http://$IP_ADDRESS"
echo "👤 Admin Login: admin / admin123"







