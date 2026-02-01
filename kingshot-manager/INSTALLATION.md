# 🚀 DEPLOYMENT INSTRUCTIONS

## Complete Step-by-Step Guide to Deploy Kingshot Bot Manager

---

## Prerequisites

- Linux VPS (Ubuntu 20.04+ recommended)
- Windows VM running Kingshot bot (accessible at 192.168.122.6)
- Domain: kingshot.vernaumier.com (configured in Cloudflare)
- Root/sudo access to VPS

---

## PART 1: Upload Files to VPS

### Option A: Using SCP

```bash
# From your local machine
cd /path/to/kingshot-manager
scp -r . root@YOUR_VPS_IP:/opt/kingshot-manager/
```

### Option B: Using Git

```bash
# On your VPS
cd /opt
git clone YOUR_GIT_REPO kingshot-manager
```

---

## PART 2: Run Deployment Script

```bash
# SSH into your VPS
ssh root@YOUR_VPS_IP

# Navigate to directory
cd /opt/kingshot-manager

# Make script executable
chmod +x deploy.sh

# Run deployment
./deploy.sh
```

**The script will:**
- ✅ Install Python 3, pip, nginx, certbot
- ✅ Create Python virtual environment
- ✅ Install all dependencies
- ✅ Mount Windows VM share via SMB
- ✅ Create systemd services
- ✅ Configure nginx

---

## PART 3: Configure Telegram Bot

### Step 1: Create Bot with @BotFather

1. Open Telegram
2. Search for `@BotFather`
3. Send: `/newbot`
4. Bot asks: "Alright, a new bot. How are we going to call it?"
5. Reply: `Kingshot Manager`
6. Bot asks: "Good. Now let's choose a username for your bot"
7. Reply: `YourName_Kingshot_Bot` (must end with 'bot')
8. **Copy the token** (looks like: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Step 2: Get Your User ID

1. In Telegram, search for `@userinfobot`
2. Send: `/start`
3. **Copy your user ID** (will be a number like: `123456789`)

### Step 3: Update Configuration

```bash
# Edit config file
nano /opt/kingshot-manager/config.yaml
```

**Replace these two values:**
```yaml
TELEGRAM_BOT_TOKEN: "PASTE_YOUR_BOT_TOKEN_HERE"
TELEGRAM_ADMIN_ID: "PASTE_YOUR_USER_ID_HERE"
```

**Press:**
- `Ctrl + O` to save
- `Enter` to confirm
- `Ctrl + X` to exit

---

## PART 4: Configure Cloudflare DNS

1. Go to **Cloudflare Dashboard**
2. Select your domain: `vernaumier.com`
3. Click **DNS** in left menu
4. Click **Add record**

**Settings:**
- Type: `A`
- Name: `kingshot`
- IPv4 address: `YOUR_VPS_IP` (e.g., `123.45.67.89`)
- Proxy status: **DNS only** (grey cloud ☁️, NOT orange 🟠)
- TTL: `Auto`

5. Click **Save**

**Wait 2-5 minutes for DNS to propagate**

Test: `ping kingshot.vernaumier.com` (should return your VPS IP)

---

## PART 5: Get SSL Certificate

```bash
# Run certbot
sudo certbot --nginx -d kingshot.vernaumier.com
```

**Follow prompts:**
1. Enter email: `your@email.com`
2. Agree to terms: `Y`
3. Share email: `N` (optional)
4. Redirect HTTP to HTTPS: `2` (Yes, redirect)

**Certificate will auto-renew every 90 days**

---

## PART 6: Start Services

```bash
# Start web application
sudo systemctl start kingshot-manager
sudo systemctl enable kingshot-manager

# Start Telegram bot
sudo systemctl start kingshot-telegram
sudo systemctl enable kingshot-telegram

# Check status (should say "active (running)")
sudo systemctl status kingshot-manager
sudo systemctl status kingshot-telegram
```

**Expected output:**
```
● kingshot-manager.service - Kingshot Bot Manager Web Service
     Loaded: loaded
     Active: active (running)
```

**If you see errors, check logs:**
```bash
sudo journalctl -u kingshot-manager -n 50
sudo journalctl -u kingshot-telegram -n 50
```

---

## PART 7: Verify Everything Works

### Test Web Interface

1. Open browser
2. Go to: `https://kingshot.vernaumier.com`
3. You should see the dashboard

### Test Telegram Bot

1. Open Telegram
2. Search for your bot: `@YourName_Kingshot_Bot`
3. Send: `/start`
4. Bot should reply with welcome message
5. Send: `/accounts`
6. Bot should list your accounts

---

## PART 8: First Use

### Select Accounts

```
You: /select all
Bot: ✅ Selected 5 accounts: ...
```

### Enable Training

```
You: /train on
Bot: ✅ Training enabled for 5/5 accounts
```

### Apply a Profile

```
You: /profiles
Bot: 📁 Available Profiles:
     • normal
     • disable_missions
     • disable_gather

You: /profile normal
Bot: ✅ Applied profile 'normal' to 5/5 accounts
```

---

## Troubleshooting

### Problem: SMB Mount Not Working

**Check mount:**
```bash
mount | grep kingshot
```

**If empty, manually mount:**
```bash
sudo mount -t cifs //192.168.122.6/KingshotBot /mnt/kingshot \
  -o username=admin,password=sinGapore2314,vers=3.0
```

**Check Windows VM:**
1. Ensure VM is running
2. Ping VM: `ping 192.168.122.6`
3. Check if `C:\Users\admin\AppData\Roaming\KingshotBot` is shared

---

### Problem: Web Interface Shows Error

**Check if service is running:**
```bash
sudo systemctl status kingshot-manager
```

**Check logs:**
```bash
sudo journalctl -u kingshot-manager -f
```

**Restart service:**
```bash
sudo systemctl restart kingshot-manager
```

---

### Problem: Telegram Bot Not Responding

**Check if service is running:**
```bash
sudo systemctl status kingshot-telegram
```

**Check logs:**
```bash
sudo journalctl -u kingshot-telegram -f
```

**Verify token in config:**
```bash
grep TELEGRAM_BOT_TOKEN /opt/kingshot-manager/config.yaml
```

**Restart bot:**
```bash
sudo systemctl restart kingshot-telegram
```

---

### Problem: SSL Certificate Failed

**Make sure:**
1. DNS is properly configured
2. kingshot.vernaumier.com points to VPS IP
3. Cloudflare proxy is OFF (grey cloud)
4. Port 80 and 443 are open

**Try again:**
```bash
sudo certbot --nginx -d kingshot.vernaumier.com
```

---

## Useful Commands

### View Real-Time Logs

```bash
# Web app logs
sudo journalctl -u kingshot-manager -f

# Telegram bot logs
sudo journalctl -u kingshot-telegram -f

# Both at once
sudo journalctl -u kingshot-manager -u kingshot-telegram -f
```

### Restart Services

```bash
sudo systemctl restart kingshot-manager
sudo systemctl restart kingshot-telegram
```

### Stop Services

```bash
sudo systemctl stop kingshot-manager
sudo systemctl stop kingshot-telegram
```

### Check File Permissions

```bash
ls -la /mnt/kingshot/accounts/
```

### Test API Directly

```bash
curl http://localhost:8080/api/status
```

---

## Daily Use

### Via Telegram

Most common:
- `/accounts` - See all accounts
- `/select all` - Select all
- `/train on/off` - Toggle training
- `/gather on/off` - Toggle gathering
- `/profile normal` - Apply profile

### Via Web

1. Go to: https://kingshot.vernaumier.com
2. Select accounts (checkboxes)
3. Use quick actions or detailed config
4. Click "Apply Changes"

---

## Need Help?

1. **Check logs first** - Most issues show error messages in logs
2. **Verify Windows VM** - Ensure it's running and accessible
3. **Check services** - Make sure both services are running
4. **Test locally** - Try `curl http://localhost:8080/api/status`
5. **Restart services** - Often fixes temporary issues

---

## Success Checklist

✅ Files uploaded to `/opt/kingshot-manager`  
✅ `deploy.sh` executed successfully  
✅ Telegram bot token configured  
✅ Telegram user ID configured  
✅ Cloudflare DNS points to VPS  
✅ SSL certificate installed  
✅ Both services running  
✅ Can access web interface  
✅ Telegram bot responds  
✅ Can see accounts in both interfaces  

**If all checked, you're done! 🎉**

---

## What's Next?

- Create custom profiles
- Set up automated backups
- Fine-tune automation settings
- Monitor account progress

Enjoy your automated Kingshot management! 🎮
