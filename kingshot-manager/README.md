# ⚡ Kingshot Manager

**Professional web-based management system for Kingshot Bot accounts**

Manage multiple Kingshot Bot accounts through an intuitive web interface and Telegram bot. Configure training, gathering, building, and all automation settings in bulk. Apply profiles for quick configuration changes.

---

## ✨ Features

### 🌐 Web Dashboard
- **Account Management** - View and manage all accounts in one place
- **Bulk Operations** - Apply settings to multiple accounts simultaneously
- **Training Control** - Configure strategy, troop types, resource usage
- **Gathering Management** - Set priorities, march count, resource preferences
- **Auto-Claim Settings** - Toggle all claim features easily
- **Profile System** - Apply pre-built or custom configuration profiles
- **Backup Management** - Automatic backups before changes

### 🤖 Telegram Bot
- **Remote Control** - Manage accounts from your phone
- **Quick Commands** - Enable/disable features instantly
- **Profile Application** - Apply profiles with a single command
- **Status Updates** - Check current configuration anytime

### 🔧 Technical Features
- **REST API** - Full API for automation and integration
- **Real-time Updates** - Changes apply immediately
- **Multi-account Support** - Manage 5, 10, 50+ accounts effortlessly
- **Profile Templates** - 5 built-in profiles + create custom ones
- **Secure** - Password-protected interface, optional SSL support

---

## 🚀 Quick Start

### Prerequisites
- Linux VPS (Ubuntu 20.04+)
- Python 3.9+
- Access to Kingshot Bot account files
- (Optional) Telegram account

### One-Command Installation

```bash
cd /opt/kingshot-manager
chmod +x deploy.sh
./deploy.sh
```

The script will:
1. Install all dependencies
2. Set up Python environment
3. Configure the application
4. Create system services
5. Start the web server

After installation, access the dashboard at: `http://YOUR_SERVER_IP:8080`

**Default login:**
- Username: `admin`
- Password: (set during installation)

For detailed setup instructions, see [DEPLOYMENT.md](DEPLOYMENT.md)

---

## 📖 Usage

### Web Interface

1. **Select Accounts**
   - Click accounts in the sidebar
   - Use "SELECT ALL" button
   - Or filter by alliance tag

2. **Configure Settings**
   - Choose Training, Gathering, or Auto-Claim tab
   - Adjust settings as needed
   - Click "APPLY" button

3. **Use Profiles**
   - Go to Profiles tab
   - Click a profile card to apply
   - Creates custom profiles from current settings

### Telegram Bot

```
/select all              # Select all accounts
/train on                # Enable training
/gather off              # Disable gathering
/profile Full Farm Mode  # Apply profile
/status                  # Check selection
```

### API

All features are also available via REST API:

```bash
# List accounts
curl -u admin:password http://localhost:8080/api/accounts

# Apply profile
curl -u admin:password -X POST http://localhost:8080/api/profiles/Full%20Farm%20Mode/apply \
  -H "Content-Type: application/json" \
  -d '{"account_uids": [155997445, 285010965]}'
```

---

## 📋 Built-in Profiles

### 🌾 Full Farm Mode
Maximum resource farming - all gathering enabled, training on highest tier, building prioritized

### 🛡️ Safe AFK
Safe mode for being away - no gathering, auto-shield enabled, only safe activities

### ⚔️ Rally Mode
Optimized for alliance activities - rally participation, reinforcement, no gathering

### 🎯 Arena Focus
Optimized for arena ranking - continuous archer training, limited gathering

### 🏗️ Builder Mode
Focus on development - prioritize resource buildings, balanced gathering

---

## 🔧 Configuration

### File Structure

```
/opt/kingshot-manager/
├── app/
│   ├── main.py              # FastAPI application
│   ├── accounts.py          # Account management
│   ├── profiles.py          # Profile system
│   ├── telegram_bot.py      # Telegram integration
│   └── models.py            # Data models
├── static/
│   └── index.html           # Web dashboard
├── profiles/
│   ├── builtin/             # Built-in profiles
│   └── custom/              # User-created profiles
├── backups/                 # Automatic backups
├── config.yaml              # Main configuration
├── requirements.txt         # Python dependencies
├── deploy.sh                # Deployment script
└── DEPLOYMENT.md            # Detailed guide
```

### Key Configuration (config.yaml)

```yaml
app:
  host: "0.0.0.0"
  port: 8080
  admin_password: "your_secure_password"

accounts:
  path: "/path/to/accounts"

telegram:
  enabled: true
  bot_token: "YOUR_TOKEN"
  admin_chat_id: "YOUR_CHAT_ID"
```

---

## 🛠️ Administration

### View Logs

```bash
# Web server
sudo journalctl -u kingshot-manager -f

# Telegram bot
sudo journalctl -u kingshot-telegram -f
```

### Restart Services

```bash
sudo systemctl restart kingshot-manager
sudo systemctl restart kingshot-telegram
```

### Create Backup

Backups are automatic, but you can create manual backups:

```bash
# Via web interface: Click backup button
# Via Telegram: /backup
# Via API:
curl -u admin:password -X POST http://localhost:8080/api/backups/create
```

---

## 🔐 Security

### Recommended Setup

1. **Change Default Password**
   ```bash
   nano config.yaml
   # Change admin_password
   sudo systemctl restart kingshot-manager
   ```

2. **Use HTTPS** (with nginx + Let's Encrypt)
   ```bash
   sudo apt install nginx certbot python3-certbot-nginx
   sudo certbot --nginx -d your-domain.com
   ```

3. **Firewall**
   ```bash
   sudo ufw allow 22    # SSH
   sudo ufw allow 80    # HTTP
   sudo ufw allow 443   # HTTPS
   sudo ufw enable
   ```

---

## 🐛 Troubleshooting

### Can't Access Dashboard

```bash
# Check service status
sudo systemctl status kingshot-manager

# Check port
sudo netstat -tlnp | grep 8080

# View recent logs
sudo journalctl -u kingshot-manager -n 50
```

### Accounts Not Loading

```bash
# Verify path
ls -la /path/to/accounts/

# Check permissions
sudo chown -R $USER:$USER /path/to/accounts/

# Test manually
cd /opt/kingshot-manager
source venv/bin/activate
python3 -c "from app.accounts import AccountManager; print(len(AccountManager('/path/to/accounts', './backups').list_accounts()))"
```

### Telegram Bot Not Responding

```bash
# Check status
sudo systemctl status kingshot-telegram

# View logs
sudo journalctl -u kingshot-telegram -n 50

# Restart
sudo systemctl restart kingshot-telegram
```

---

## 📚 Documentation

- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Complete deployment guide
- **[API Documentation](http://localhost:8080/docs)** - Auto-generated API docs (when server is running)

---

## 🎯 Roadmap

- [ ] Google Drive integration for backup storage
- [ ] Discord bot integration
- [ ] Mobile app (monitoring only)
- [ ] Scheduled profile switching
- [ ] Advanced analytics dashboard
- [ ] Multi-user support with permissions

---

## 📄 License

Proprietary software for personal use.

---

## 🤝 Support

For issues, questions, or feature requests, please contact the administrator.

---

## 🎉 Quick Tips

1. **Use Profiles** - Instead of configuring everything manually, use built-in profiles
2. **Backup Before Experiments** - Manual backup before trying new strategies
3. **Check Status Regularly** - Use Telegram `/status` command
4. **Create Custom Profiles** - Save your successful configurations as profiles
5. **Monitor Logs** - Keep an eye on logs for any issues

---

**Happy Automating! 🎮👑**
