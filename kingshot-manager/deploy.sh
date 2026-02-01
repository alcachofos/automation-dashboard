#!/bin/bash

# Kingshot Manager Deployment Script
# This script will set up the complete system on your Linux VPS

set -e  # Exit on error

echo "========================================"
echo "  Kingshot Bot Manager - Deployment"
echo "========================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_step() {
    echo -e "${GREEN}[STEP]${NC} $1"
}

print_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    print_error "Please run as root (sudo ./deploy.sh)"
    exit 1
fi

print_step "Installing system dependencies..."
apt-get update
apt-get install -y python3 python3-pip python3-venv cifs-utils nginx certbot python3-certbot-nginx

# Create application directory
APP_DIR="/opt/kingshot-manager"
print_step "Creating application directory: $APP_DIR"
mkdir -p $APP_DIR
cd $APP_DIR

# Create virtual environment
print_step "Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
print_step "Installing Python packages..."
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
print_step "Creating directories..."
mkdir -p profiles/builtin profiles/custom backups static logs

# Mount Windows VM share
print_step "Configuring SMB mount..."

# Create mount point
mkdir -p /mnt/kingshot

# Add to fstab for persistent mount
FSTAB_ENTRY="//192.168.122.6/KingshotBot /mnt/kingshot cifs username=admin,password=sinGapore2314,iocharset=utf8,file_mode=0777,dir_mode=0777,vers=3.0 0 0"

if ! grep -q "/mnt/kingshot" /etc/fstab; then
    echo "$FSTAB_ENTRY" >> /etc/fstab
    print_step "Added SMB mount to /etc/fstab"
else
    print_warn "SMB mount already in /etc/fstab"
fi

# Mount now
print_step "Mounting Windows VM share..."
mount -a || print_warn "Mount failed - will retry after reboot"

# Test mount
if [ -d "/mnt/kingshot/accounts" ]; then
    print_step "✓ Windows VM share mounted successfully!"
    ACCOUNT_COUNT=$(ls /mnt/kingshot/accounts/*.json 2>/dev/null | wc -l)
    echo "   Found $ACCOUNT_COUNT account files"
else
    print_error "Could not access /mnt/kingshot/accounts"
    print_warn "Please check Windows VM sharing is enabled and credentials are correct"
fi

# Create systemd service for FastAPI
print_step "Creating systemd service for web application..."
cat > /etc/systemd/system/kingshot-manager.service <<'EOF'
[Unit]
Description=Kingshot Bot Manager Web Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/kingshot-manager
Environment="PATH=/opt/kingshot-manager/venv/bin"
ExecStart=/opt/kingshot-manager/venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8080
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Create systemd service for Telegram bot
print_step "Creating systemd service for Telegram bot..."
cat > /etc/systemd/system/kingshot-telegram.service <<'EOF'
[Unit]
Description=Kingshot Bot Manager Telegram Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/kingshot-manager
Environment="PATH=/opt/kingshot-manager/venv/bin"
ExecStart=/opt/kingshot-manager/venv/bin/python app/telegram_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd
systemctl daemon-reload

# Configure nginx
print_step "Configuring nginx..."
cat > /etc/nginx/sites-available/kingshot <<'EOF'
server {
    listen 80;
    server_name kingshot.vernaumier.com;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
EOF

# Enable nginx site
ln -sf /etc/nginx/sites-available/kingshot /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx || print_warn "Nginx configuration failed"

echo ""
echo "========================================"
echo "  Configuration Required"
echo "========================================"
echo ""
echo "Please complete the following manual steps:"
echo ""
echo "1. Create Telegram Bot:"
echo "   - Open Telegram and message @BotFather"
echo "   - Send: /newbot"
echo "   - Follow instructions to get your bot token"
echo "   - Copy the token"
echo ""
echo "2. Get your Telegram User ID:"
echo "   - Message @userinfobot on Telegram"
echo "   - Copy your user ID"
echo ""
echo "3. Update config.yaml:"
echo "   - Edit: /opt/kingshot-manager/config.yaml"
echo "   - Replace YOUR_BOT_TOKEN_HERE with your bot token"
echo "   - Replace YOUR_TELEGRAM_USER_ID with your user ID"
echo ""
echo "4. Configure Cloudflare DNS:"
echo "   - Go to Cloudflare dashboard"
echo "   - Add A record: kingshot.vernaumier.com → Your_VPS_IP"
echo "   - Set Proxy status: DNS only (grey cloud)"
echo ""
echo "5. Get SSL certificate:"
echo "   sudo certbot --nginx -d kingshot.vernaumier.com"
echo ""
echo "6. Start services:"
echo "   sudo systemctl start kingshot-manager"
echo "   sudo systemctl start kingshot-telegram"
echo "   sudo systemctl enable kingshot-manager"
echo "   sudo systemctl enable kingshot-telegram"
echo ""
echo "7. Check status:"
echo "   sudo systemctl status kingshot-manager"
echo "   sudo systemctl status kingshot-telegram"
echo ""
echo "8. View logs:"
echo "   sudo journalctl -u kingshot-manager -f"
echo "   sudo journalctl -u kingshot-telegram -f"
echo ""
echo "========================================"
echo "  Deployment Complete!"
echo "========================================"
echo ""
