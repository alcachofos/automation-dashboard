# Kingshot Manager - Complete Deployment Guide

## 🚀 Quick Overview

This system allows you to manage all your Kingshot Bot accounts through:
- **Web Dashboard** - Full-featured interface accessible from any browser
- **Telegram Bot** - Quick commands on the go
- **REST API** - For automation and integration

---

## 📋 Prerequisites

### 1. System Requirements
- Linux VPS (Ubuntu 20.04+ recommended)
- Python 3.9 or higher
- 2GB RAM minimum
- Windows VM with Kingshot Bot running

### 2. Access Requirements
- SSH access to your Linux VPS
- Access to the Windows VM's file system
- (Optional) Telegram account for bot integration

---

## 🔧 Installation Steps

### Step 1: Install System Dependencies

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and required packages
sudo apt install -y python3 python3-pip python3-venv git

# Install CIFS utilities (for mounting Windows shares)
sudo apt install -y cifs-utils
```

### Step 2: Download and Setup Project

```bash
# Create directory
sudo mkdir -p /opt/kingshot-manager
sudo chown $USER:$USER /opt/kingshot-manager
cd /opt/kingshot-manager

# If you have the files, extract them here
# Otherwise, create the structure manually (files provided separately)
```

### Step 3: Setup Python Virtual Environment

```bash
cd /opt/kingshot-manager

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 4: Mount Windows VM Accounts Directory

You have several options:

#### Option A: Direct Mount (if VM shares folder)

```bash
# Create mount point
sudo mkdir -p /mnt/kingshot

# Mount Windows share (replace with your details)
sudo mount -t cifs //VM_IP_ADDRESS/KingshotBot /mnt/kingshot \
  -o username=admin,password=YOUR_PASSWORD,uid=$(id -u),gid=$(id -g)

# Test access
ls /mnt/kingshot/accounts/

# Make it permanent (add to /etc/fstab)
echo "//VM_IP_ADDRESS/KingshotBot /mnt/kingshot cifs username=admin,password=YOUR_PASSWORD,uid=$(id -u),gid=$(id -g) 0 0" | sudo tee -a /etc/fstab
```

#### Option B: Copy Files Periodically (simpler but less real-time)

```bash
# Create local directory
mkdir -p /opt/kingshot-manager/accounts

# Copy files from VM (run this periodically or via cron)
scp -r admin@VM_IP:"C:/Users/admin/AppData/Roaming/KingshotBot/accounts/*" /opt/kingshot-manager/accounts/
```

#### Option C: Symbolic Link (if both are on same host)

```bash
ln -s /path/to/vm/accounts /opt/kingshot-manager/accounts
```

### Step 5: Configure the Application

Edit the configuration file:

```bash
nano config.yaml
```

**Important settings to change:**

```yaml
app:
  admin_password: "YOUR_SECURE_PASSWORD_HERE"  # Change this!

accounts:
  path: "/mnt/kingshot/accounts"  # Adjust based on your setup
  
telegram:
  enabled: false  # Set to true if using Telegram
  bot_token: "YOUR_BOT_TOKEN"  # Get from @BotFather
  admin_chat_id: "YOUR_CHAT_ID"  # Get from @userinfobot
```

### Step 6: Test the Installation

```bash
# Activate virtual environment
source /opt/kingshot-manager/venv/bin/activate

# Test if accounts are accessible
python3 << EOF
from app.accounts import AccountManager
manager = AccountManager('/mnt/kingshot/accounts', './backups')
accounts = manager.list_accounts()
print(f"Found {len(accounts)} accounts")
for acc in accounts:
    print(f"  - {acc.name} ({acc.power} power)")
EOF
```

If you see your accounts listed, you're good to go!

---

## 🌐 Running the Web Server

### Manual Start (for testing)

```bash
cd /opt/kingshot-manager
source venv/bin/activate
python3 app/main.py
```

Open your browser to: `http://YOUR_VPS_IP:8080`

Default login:
- Username: `admin`
- Password: (whatever you set in config.yaml)

### Automatic Start (Production)

Create a systemd service:

```bash
sudo nano /etc/systemd/system/kingshot-manager.service
```

Paste this content:

```ini
[Unit]
Description=Kingshot Manager Web Server
After=network.target

[Service]
Type=simple
User=YOUR_USERNAME
WorkingDirectory=/opt/kingshot-manager
Environment="PATH=/opt/kingshot-manager/venv/bin"
ExecStart=/opt/kingshot-manager/venv/bin/python app/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Replace `YOUR_USERNAME` with your Linux username.

Enable and start the service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable kingshot-manager
sudo systemctl start kingshot-manager

# Check status
sudo systemctl status kingshot-manager

# View logs
sudo journalctl -u kingshot-manager -f
```

---

## 🤖 Setting Up Telegram Bot (Optional)

### Step 1: Create Telegram Bot

1. Open Telegram and search for `@BotFather`
2. Send `/newbot`
3. Follow prompts to name your bot
4. Copy the API token you receive

### Step 2: Get Your Chat ID

1. Search for `@userinfobot` in Telegram
2. Start a chat with it
3. It will send you your chat ID

### Step 3: Configure

Update `config.yaml`:

```yaml
telegram:
  enabled: true
  bot_token: "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11"
  admin_chat_id: "123456789"
```

### Step 4: Start Telegram Bot

Create another systemd service:

```bash
sudo nano /etc/systemd/system/kingshot-telegram.service
```

Content:

```ini
[Unit]
Description=Kingshot Manager Telegram Bot
After=network.target

[Service]
Type=simple
User=YOUR_USERNAME
WorkingDirectory=/opt/kingshot-manager
Environment="PATH=/opt/kingshot-manager/venv/bin"
ExecStart=/opt/kingshot-manager/venv/bin/python app/telegram_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl daemon-reload
sudo systemctl enable kingshot-telegram
sudo systemctl start kingshot-telegram
sudo systemctl status kingshot-telegram
```

### Step 5: Test Telegram Bot

Send `/start` to your bot in Telegram. It should respond with available commands.

---

## 🔐 Security Recommendations

### 1. Use Nginx as Reverse Proxy (Recommended for Production)

```bash
sudo apt install -y nginx

sudo nano /etc/nginx/sites-available/kingshot-manager
```

Content:

```nginx
server {
    listen 80;
    server_name your-domain.com;  # or your VPS IP
    
    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

Enable and restart:

```bash
sudo ln -s /etc/nginx/sites-available/kingshot-manager /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 2. Add SSL Certificate (HTTPS)

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### 3. Firewall Setup

```bash
# Allow SSH, HTTP, HTTPS
sudo ufw allow 22
sudo ufw allow 80
sudo ufw allow 443
sudo ufw enable
```

---

## 📖 Usage Guide

### Web Dashboard

1. **Select Accounts**
   - Click accounts in the sidebar to select them
   - Use "SELECT ALL" or "CLEAR" buttons
   - Selected accounts shown with checkmark

2. **Quick Actions**
   - Enable/Disable training or gathering instantly
   - Applied to all selected accounts

3. **Training Tab**
   - Configure training strategy
   - Select troop types
   - Toggle resource bags and speedups

4. **Gathering Tab**
   - Set max marches and gather levels
   - Drag to reorder resource priorities
   - Toggle alliance territory preference

5. **Auto-Claim Tab**
   - Quick enable/disable for claim features
   - Applied instantly to selected accounts

6. **Profiles Tab**
   - Apply pre-built profiles
   - Create custom profiles
   - Quick configuration presets

### Telegram Commands

```bash
/start        - Show available commands
/accounts     - List all accounts
/select all   - Select all accounts
/select UID1,UID2  - Select specific accounts
/train on     - Enable training for selected
/train off    - Disable training for selected
/gather on    - Enable gathering for selected
/gather off   - Disable gathering for selected
/profile Name - Apply profile to selected accounts
/status       - Show current selection
/backup       - Create backup
```

**Example workflow:**

```
You: /select all
Bot: ✓ Selected 5 accounts

You: /train on
Bot: Training ✓ enabled for 5/5 accounts

You: /profile Full Farm Mode
Bot: ✓ Applied profile 'Full Farm Mode' to 5/5 accounts
```

---

## 🔧 Maintenance

### View Logs

```bash
# Web server logs
sudo journalctl -u kingshot-manager -f

# Telegram bot logs
sudo journalctl -u kingshot-telegram -f

# Last 100 lines
sudo journalctl -u kingshot-manager -n 100
```

### Restart Services

```bash
sudo systemctl restart kingshot-manager
sudo systemctl restart kingshot-telegram
```

### Update Application

```bash
cd /opt/kingshot-manager
source venv/bin/activate

# Pull updates (if using git)
git pull

# Or replace files manually

# Restart services
sudo systemctl restart kingshot-manager
sudo systemctl restart kingshot-telegram
```

### Backup Management

Backups are automatically created before changes. They're stored in:
```
/opt/kingshot-manager/backups/
```

To restore a backup:
1. Go to web interface
2. Navigate to backups section (or use API)
3. Select backup timestamp
4. Click restore

Or manually:
```bash
# Copy backup files back
cp /opt/kingshot-manager/backups/20260201_143000/* /mnt/kingshot/accounts/
```

---

## 🐛 Troubleshooting

### Can't Access Web Interface

```bash
# Check if service is running
sudo systemctl status kingshot-manager

# Check if port is open
sudo netstat -tlnp | grep 8080

# Check logs for errors
sudo journalctl -u kingshot-manager -n 50
```

### Accounts Not Loading

```bash
# Verify mount point
ls -la /mnt/kingshot/accounts/

# Check permissions
sudo chown -R $USER:$USER /mnt/kingshot/

# Test account manager manually
cd /opt/kingshot-manager
source venv/bin/activate
python3 -c "from app.accounts import AccountManager; print(AccountManager('/mnt/kingshot/accounts', './backups').list_accounts())"
```

### Telegram Bot Not Responding

```bash
# Check service status
sudo systemctl status kingshot-telegram

# View logs
sudo journalctl -u kingshot-telegram -f

# Verify token
grep bot_token config.yaml
```

### Permission Denied Errors

```bash
# Fix ownership
sudo chown -R $USER:$USER /opt/kingshot-manager

# Fix permissions
chmod +x /opt/kingshot-manager/venv/bin/*
```

---

## 📞 Support & Further Help

### Common Issues

1. **"Account files not found"**
   - Check mount point is correct
   - Verify Windows VM is accessible
   - Check file permissions

2. **"Authentication failed"**
   - Verify password in config.yaml
   - Clear browser cache
   - Check if using correct username (admin)

3. **"Changes not applying"**
   - Wait 10-30 seconds for bot to pick up changes
   - Check bot is actually running on Windows VM
   - Verify JSON files are being updated

### Need More Help?

- Check logs: `sudo journalctl -u kingshot-manager -f`
- Test API directly: `curl -u admin:password http://localhost:8080/api/accounts`
- Verify Python installation: `python3 --version`

---

## 🎉 You're All Set!

Your Kingshot Manager is now fully operational. You can now:

✅ Manage all accounts from one interface
✅ Apply changes in bulk
✅ Use profiles for quick configuration
✅ Control everything via Telegram
✅ Automatic backups before changes

**Access your dashboard:**
- Web: `http://your-vps-ip:8080`
- Telegram: Send `/start` to your bot

Enjoy automating your Kingshot empire! 🎮👑
