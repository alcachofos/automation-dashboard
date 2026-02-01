import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes, MessageHandler, filters
)
import yaml
from pathlib import Path
from typing import List, Dict

from app.accounts import AccountManager
from app.profiles import ProfileManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load configuration
with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

# Initialize managers
account_manager = AccountManager(
    accounts_path=config["ACCOUNTS_PATH"],
    backups_path=config["BACKUPS_PATH"]
)

profile_manager = ProfileManager(
    profiles_path=config["PROFILES_PATH"]
)

# Store user's selected accounts
user_selections: Dict[int, List[int]] = {}


def format_power(power: int) -> str:
    """Format power number to readable string"""
    if power >= 1_000_000:
        return f"{power / 1_000_000:.1f}M"
    elif power >= 1_000:
        return f"{power / 1_000:.1f}K"
    return str(power)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command - welcome message"""
    welcome_text = (
        "🎮 *Kingshot Bot Manager*\n\n"
        "Control your Kingshot accounts remotely!\n\n"
        "*Quick Commands:*\n"
        "/accounts - List all accounts\n"
        "/select - Select accounts\n"
        "/status - Show current selection\n"
        "/profiles - List available profiles\n\n"
        "*Actions:*\n"
        "/train <on/off> - Toggle training\n"
        "/gather <on/off> - Toggle gathering\n"
        "/build <on/off> - Toggle building\n"
        "/arena <on/off> - Toggle arena\n"
        "/profile <name> - Apply profile\n\n"
        "/help - Show all commands"
    )
    await update.message.reply_text(welcome_text, parse_mode='Markdown')


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Help command"""
    help_text = (
        "*📖 Kingshot Bot Manager Commands*\n\n"
        "*Account Management:*\n"
        "/accounts - List all accounts with power and status\n"
        "/select <uids/names/all> - Select accounts for actions\n"
        "  Examples:\n"
        "  • /select all\n"
        "  • /select 155997445\n"
        "  • /select Vernau Forest, Vernau Pond\n"
        "/status - Show currently selected accounts\n"
        "/clear - Clear account selection\n\n"
        "*Quick Actions:*\n"
        "/train <on/off> - Enable/disable training\n"
        "/gather <on/off> - Enable/disable gathering\n"
        "/build <on/off> - Enable/disable building\n"
        "/arena <on/off> - Enable/disable arena\n"
        "/research <on/off> - Enable/disable research\n\n"
        "*Profiles:*\n"
        "/profiles - List all available profiles\n"
        "/profile <name> - Apply profile to selected accounts\n"
        "/profileinfo <name> - Show profile details\n\n"
        "*Backups:*\n"
        "/backup - Create backup now\n"
        "/backups - List all backups\n"
        "/restore <name> - Restore backup\n\n"
        "*System:*\n"
        "/sys - System status\n"
        "/help - This help message\n"
    )
    await update.message.reply_text(help_text, parse_mode='Markdown')


async def list_accounts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all accounts"""
    try:
        accounts = account_manager.get_all_accounts()
        
        if not accounts:
            await update.message.reply_text("❌ No accounts found!")
            return
        
        message_lines = ["*📋 Accounts:*\n"]
        
        for acc in accounts:
            power_str = format_power(acc.power)
            alliance = f"[{acc.alliance}]" if acc.alliance else ""
            message_lines.append(
                f"• `{acc.uid}` - {acc.name} {alliance}\n"
                f"  Castle {acc.castle_level} • {power_str} • K{acc.kingdom}"
            )
        
        message = "\n".join(message_lines)
        await update.message.reply_text(message, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Error listing accounts: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def select_accounts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Select accounts for actions"""
    user_id = update.effective_user.id
    
    if not context.args:
        await update.message.reply_text(
            "Usage: /select <uids/names/all>\n"
            "Examples:\n"
            "• /select all\n"
            "• /select 155997445,285010965\n"
            "• /select Vernau Forest"
        )
        return
    
    try:
        accounts = account_manager.get_all_accounts()
        selection = " ".join(context.args)
        
        if selection.lower() == "all":
            selected = [acc.uid for acc in accounts]
        elif selection.isdigit() or "," in selection:
            # UIDs provided
            uids_str = selection.replace(",", " ").split()
            selected = [int(uid) for uid in uids_str if uid.isdigit()]
        else:
            # Names provided
            selected = []
            search_terms = selection.lower()
            for acc in accounts:
                if search_terms in acc.name.lower():
                    selected.append(acc.uid)
        
        if not selected:
            await update.message.reply_text("❌ No matching accounts found!")
            return
        
        # Store selection
        user_selections[user_id] = selected
        
        # Build response
        selected_accounts = [acc for acc in accounts if acc.uid in selected]
        names = [acc.name for acc in selected_accounts]
        
        response = (
            f"✅ Selected {len(selected)} accounts:\n"
            + "\n".join(f"• {name}" for name in names)
        )
        
        await update.message.reply_text(response)
        
    except Exception as e:
        logger.error(f"Error selecting accounts: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def show_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show currently selected accounts"""
    user_id = update.effective_user.id
    
    if user_id not in user_selections or not user_selections[user_id]:
        await update.message.reply_text("No accounts selected. Use /select to choose accounts.")
        return
    
    try:
        accounts = account_manager.get_all_accounts()
        selected_uids = user_selections[user_id]
        selected_accounts = [acc for acc in accounts if acc.uid in selected_uids]
        
        message_lines = [f"*📌 Selected Accounts ({len(selected_accounts)}):*\n"]
        for acc in selected_accounts:
            power_str = format_power(acc.power)
            message_lines.append(f"• {acc.name} ({power_str})")
        
        await update.message.reply_text("\n".join(message_lines), parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Error showing status: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def clear_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Clear account selection"""
    user_id = update.effective_user.id
    
    if user_id in user_selections:
        del user_selections[user_id]
    
    await update.message.reply_text("✅ Selection cleared")


async def quick_action(update: Update, context: ContextTypes.DEFAULT_TYPE, action: str):
    """Perform a quick action on selected accounts"""
    user_id = update.effective_user.id
    
    if user_id not in user_selections or not user_selections[user_id]:
        await update.message.reply_text("❌ No accounts selected! Use /select first.")
        return
    
    if not context.args or context.args[0].lower() not in ["on", "off"]:
        await update.message.reply_text(f"Usage: /{action} <on/off>")
        return
    
    enabled = context.args[0].lower() == "on"
    
    action_map = {
        "train": "autoTrain",
        "gather": "autoGather",
        "build": "autoBuild",
        "arena": "autoArena",
        "research": "autoResearch"
    }
    
    if action not in action_map:
        await update.message.reply_text(f"❌ Unknown action: {action}")
        return
    
    try:
        selected_uids = user_selections[user_id]
        settings = {action_map[action]: enabled}
        
        results = account_manager.update_multiple_accounts(
            uids=selected_uids,
            settings=settings,
            create_backup=True
        )
        
        success_count = sum(1 for success in results.values() if success)
        status = "enabled" if enabled else "disabled"
        
        await update.message.reply_text(
            f"✅ {action.capitalize()} {status} for {success_count}/{len(selected_uids)} accounts"
        )
        
    except Exception as e:
        logger.error(f"Error performing action {action}: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def train_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Training toggle"""
    await quick_action(update, context, "train")


async def gather_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Gathering toggle"""
    await quick_action(update, context, "gather")


async def build_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Building toggle"""
    await quick_action(update, context, "build")


async def arena_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Arena toggle"""
    await quick_action(update, context, "arena")


async def research_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Research toggle"""
    await quick_action(update, context, "research")


async def list_profiles(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all profiles"""
    try:
        profiles = profile_manager.get_all_profiles()
        
        if not profiles:
            await update.message.reply_text("❌ No profiles found!")
            return
        
        message_lines = ["*📁 Available Profiles:*\n"]
        for profile in profiles:
            message_lines.append(f"• `{profile.name}`\n  {profile.description}")
        
        message = "\n".join(message_lines)
        await update.message.reply_text(message, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Error listing profiles: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def apply_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Apply a profile to selected accounts"""
    user_id = update.effective_user.id
    
    if user_id not in user_selections or not user_selections[user_id]:
        await update.message.reply_text("❌ No accounts selected! Use /select first.")
        return
    
    if not context.args:
        await update.message.reply_text("Usage: /profile <name>\nExample: /profile normal")
        return
    
    profile_name = " ".join(context.args)
    
    try:
        profile = profile_manager.get_profile(profile_name)
        if not profile:
            await update.message.reply_text(f"❌ Profile '{profile_name}' not found!")
            return
        
        selected_uids = user_selections[user_id]
        
        results = account_manager.update_multiple_accounts(
            uids=selected_uids,
            settings=profile.settings,
            create_backup=True
        )
        
        success_count = sum(1 for success in results.values() if success)
        
        await update.message.reply_text(
            f"✅ Applied profile '{profile_name}' to {success_count}/{len(selected_uids)} accounts"
        )
        
    except Exception as e:
        logger.error(f"Error applying profile: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def create_backup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Create a backup"""
    try:
        backup_path = account_manager.create_backup()
        backup_name = Path(backup_path).name
        await update.message.reply_text(f"✅ Backup created: `{backup_name}`", parse_mode='Markdown')
    except Exception as e:
        logger.error(f"Error creating backup: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def list_backups(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all backups"""
    try:
        backups = account_manager.list_backups()
        
        if not backups:
            await update.message.reply_text("❌ No backups found!")
            return
        
        message_lines = ["*💾 Available Backups:*\n"]
        for backup in backups[:10]:  # Show only last 10
            message_lines.append(
                f"• `{backup['name']}`\n"
                f"  {backup['num_accounts']} accounts • {backup['size_mb']:.1f}MB"
            )
        
        if len(backups) > 10:
            message_lines.append(f"\n... and {len(backups) - 10} more")
        
        message = "\n".join(message_lines)
        await update.message.reply_text(message, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Error listing backups: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def system_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show system status"""
    try:
        accounts = account_manager.get_all_accounts()
        profiles = profile_manager.get_all_profiles()
        backups = account_manager.list_backups()
        
        total_power = sum(acc.power for acc in accounts)
        power_str = format_power(total_power)
        
        status_text = (
            f"*🖥 System Status*\n\n"
            f"📊 Accounts: {len(accounts)}\n"
            f"💪 Total Power: {power_str}\n"
            f"📁 Profiles: {len(profiles)}\n"
            f"💾 Backups: {len(backups)}\n"
            f"🌐 Web: {config['SITE_URL']}\n"
            f"✅ Status: Online"
        )
        
        await update.message.reply_text(status_text, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    logger.error(f"Update {update} caused error {context.error}")


def main():
    """Start the bot"""
    token = config.get("TELEGRAM_BOT_TOKEN")
    
    if not token or token == "YOUR_BOT_TOKEN_HERE":
        logger.error("Telegram bot token not configured!")
        logger.error("Please update config.yaml with your bot token from @BotFather")
        return
    
    # Create application
    application = Application.builder().token(token).build()
    
    # Add command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("accounts", list_accounts))
    application.add_handler(CommandHandler("select", select_accounts))
    application.add_handler(CommandHandler("status", show_status))
    application.add_handler(CommandHandler("clear", clear_selection))
    application.add_handler(CommandHandler("train", train_command))
    application.add_handler(CommandHandler("gather", gather_command))
    application.add_handler(CommandHandler("build", build_command))
    application.add_handler(CommandHandler("arena", arena_command))
    application.add_handler(CommandHandler("research", research_command))
    application.add_handler(CommandHandler("profiles", list_profiles))
    application.add_handler(CommandHandler("profile", apply_profile))
    application.add_handler(CommandHandler("backup", create_backup))
    application.add_handler(CommandHandler("backups", list_backups))
    application.add_handler(CommandHandler("sys", system_status))
    
    # Error handler
    application.add_error_handler(error_handler)
    
    # Start the bot
    logger.info("🤖 Telegram bot starting...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
