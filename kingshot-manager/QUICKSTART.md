# ⚡ QUICK START GUIDE

## 📦 What You Have

A complete Kingshot Bot management system with:
- Web dashboard for visual management
- Telegram bot for mobile control
- REST API for automation
- Profile system for quick configuration
- Automatic backups

---

## 🚀 Installation (5 Minutes)

### Step 1: Upload Files to Your Server

```bash
# On your VPS
mkdir -p /opt/kingshot-manager
cd /opt/kingshot-manager

# Upload all files here (via SCP, SFTP, or direct transfer)
```

### Step 2: Run Installation Script

```bash
chmod +x deploy.sh
./deploy.sh
```

Follow the prompts to:
1. Set admin password
2. Specify accounts directory path
3. (Optional) Configure Telegram bot

### Step 3: Access Dashboard

Open browser to: `http://YOUR_SERVER_IP:8080`

Login with:
- Username: `admin`
- Password: (what you set)

---

## 📱 Telegram Setup (Optional - 2 Minutes)

### Get Bot Token
1. Open Telegram, search `@BotFather`
2. Send `/newbot`
3. Follow instructions
4. Copy the token

### Get Your Chat ID
1. Search `@userinfobot`
2. Start chat
3. Copy your ID

### Enable in Config
```bash
nano config.yaml
```

Set:
```yaml
telegram:
  enabled: true
  bot_token: "YOUR_TOKEN"
  admin_chat_id: "YOUR_ID"
```

Restart:
```bash
sudo systemctl restart kingshot-telegram
```

---

## 💡 First Steps

### 1. Select Accounts
- Click accounts in sidebar
- Or click "SELECT ALL"

### 2. Try Quick Actions
- Click "🎯 ENABLE TRAINING"
- Or "🌾 ENABLE GATHERING"

### 3. Apply a Profile
- Go to "Profiles" tab
- Click "Full Farm Mode"
- Done!

---

## 📚 Learn More

- **Full Guide:** Read `DEPLOYMENT.md`
- **Documentation:** `README.md`
- **API Docs:** `http://YOUR_IP:8080/docs` (when running)

---

## 🆘 Need Help?

### Service Not Starting
```bash
sudo journalctl -u kingshot-manager -n 50
```

### Can't See Accounts
```bash
# Check path
ls /path/to/accounts/

# Test access
cd /opt/kingshot-manager
source venv/bin/activate
python3 -c "from app.accounts import AccountManager; print(AccountManager('/your/path', './backups').list_accounts())"
```

### Telegram Bot Silent
```bash
sudo systemctl status kingshot-telegram
sudo journalctl -u kingshot-telegram -f
```

---

## ✅ Success Checklist

- [ ] Installation completed without errors
- [ ] Can access web dashboard
- [ ] Can see all accounts listed
- [ ] Quick action buttons work
- [ ] Profile application works
- [ ] (Optional) Telegram bot responds
- [ ] Backups are being created

---

**You're ready to manage your Kingshot empire! 🎮👑**

For detailed information, see `DEPLOYMENT.md` or `README.md`
