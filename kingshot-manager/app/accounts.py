import json
import shutil
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from app.models import AccountInfo, CharacterInfo

logger = logging.getLogger(__name__)


class AccountManager:
    """Manages Kingshot bot account configurations"""
    
    def __init__(self, accounts_path: str, backups_path: str):
        self.accounts_path = Path(accounts_path)
        self.backups_path = Path(backups_path)
        self.backups_path.mkdir(parents=True, exist_ok=True)
        
    def get_all_accounts(self) -> List[AccountInfo]:
        """Load all account JSON files and extract basic info"""
        accounts = []
        
        if not self.accounts_path.exists():
            logger.error(f"Accounts path does not exist: {self.accounts_path}")
            return accounts
            
        for json_file in self.accounts_path.glob("*.json"):
            try:
                data = self._load_json(json_file)
                account_info = self._extract_account_info(data)
                accounts.append(account_info)
            except Exception as e:
                logger.error(f"Error loading {json_file}: {e}")
                
        return sorted(accounts, key=lambda x: x.power, reverse=True)
    
    def get_account(self, uid: int) -> Optional[Dict[str, Any]]:
        """Load a specific account's full configuration"""
        json_file = self.accounts_path / f"{uid}.json"
        if not json_file.exists():
            return None
        return self._load_json(json_file)
    
    def update_account(self, uid: int, settings: Dict[str, Any], create_backup: bool = True) -> bool:
        """Update account configuration"""
        json_file = self.accounts_path / f"{uid}.json"
        
        if not json_file.exists():
            logger.error(f"Account {uid} not found")
            return False
        
        try:
            # Create backup if requested
            if create_backup:
                self.create_backup([uid])
            
            # Load current config
            data = self._load_json(json_file)
            
            # Update automation settings
            if "automation" not in data:
                data["automation"] = {}
            
            for key, value in settings.items():
                data["automation"][key] = value
            
            # Save updated config
            self._save_json(json_file, data)
            logger.info(f"Updated account {uid}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating account {uid}: {e}")
            return False
    
    def update_multiple_accounts(self, uids: List[int], settings: Dict[str, Any], 
                                 create_backup: bool = True) -> Dict[int, bool]:
        """Update multiple accounts with same settings"""
        if create_backup:
            self.create_backup(uids)
        
        results = {}
        for uid in uids:
            results[uid] = self.update_account(uid, settings, create_backup=False)
        
        return results
    
    def create_backup(self, uids: Optional[List[int]] = None) -> str:
        """Create timestamped backup of account configs"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = self.backups_path / timestamp
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Backup specific accounts or all
        if uids:
            files_to_backup = [self.accounts_path / f"{uid}.json" for uid in uids]
        else:
            files_to_backup = list(self.accounts_path.glob("*.json"))
        
        for json_file in files_to_backup:
            if json_file.exists():
                shutil.copy2(json_file, backup_dir / json_file.name)
        
        logger.info(f"Created backup: {backup_dir}")
        return str(backup_dir)
    
    def restore_backup(self, backup_name: str) -> bool:
        """Restore accounts from a backup"""
        backup_dir = self.backups_path / backup_name
        
        if not backup_dir.exists():
            logger.error(f"Backup not found: {backup_name}")
            return False
        
        try:
            for json_file in backup_dir.glob("*.json"):
                shutil.copy2(json_file, self.accounts_path / json_file.name)
            
            logger.info(f"Restored backup: {backup_name}")
            return True
        except Exception as e:
            logger.error(f"Error restoring backup: {e}")
            return False
    
    def list_backups(self) -> List[Dict[str, Any]]:
        """List all available backups"""
        backups = []
        
        for backup_dir in sorted(self.backups_path.iterdir(), reverse=True):
            if backup_dir.is_dir():
                files = list(backup_dir.glob("*.json"))
                backups.append({
                    "name": backup_dir.name,
                    "timestamp": backup_dir.name,
                    "num_accounts": len(files),
                    "size_mb": sum(f.stat().st_size for f in files) / (1024 * 1024)
                })
        
        return backups
    
    def cleanup_old_backups(self, keep_count: int = 30):
        """Remove old backups, keeping only the most recent ones"""
        backups = sorted(self.backups_path.iterdir(), reverse=True)
        
        for old_backup in backups[keep_count:]:
            if old_backup.is_dir():
                shutil.rmtree(old_backup)
                logger.info(f"Removed old backup: {old_backup.name}")
    
    def _extract_account_info(self, data: Dict[str, Any]) -> AccountInfo:
        """Extract account summary from full config"""
        # Get character info from rotation
        characters = data.get("characterRotation", {}).get("knownCharacters", [])
        current_char_uid = data.get("characterUid", 0)
        
        # Find current character
        current_char = None
        for char in characters:
            if char["uid"] == current_char_uid:
                current_char = char
                break
        
        # Fallback to first character if current not found
        if not current_char and characters:
            current_char = characters[0]
        
        return AccountInfo(
            uid=data.get("uid", 0),
            character_uid=current_char_uid,
            fpid=data.get("fpid", ""),
            name=current_char.get("name", "Unknown") if current_char else "Unknown",
            alliance=current_char.get("abbr", "") if current_char else "",
            power=current_char.get("power", 0) if current_char else 0,
            castle_level=current_char.get("stoveLv", 0) if current_char else 0,
            kingdom=current_char.get("kid", 0) if current_char else 0
        )
    
    def _load_json(self, file_path: Path) -> Dict[str, Any]:
        """Load JSON file with error handling"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _save_json(self, file_path: Path, data: Dict[str, Any]):
        """Save JSON file with formatting"""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
