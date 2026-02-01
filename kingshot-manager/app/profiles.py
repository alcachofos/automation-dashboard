import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from app.models import Profile

logger = logging.getLogger(__name__)


class ProfileManager:
    """Manages configuration profiles"""
    
    def __init__(self, profiles_path: str):
        self.profiles_path = Path(profiles_path)
        self.builtin_path = self.profiles_path / "builtin"
        self.custom_path = self.profiles_path / "custom"
        
        # Create directories
        self.builtin_path.mkdir(parents=True, exist_ok=True)
        self.custom_path.mkdir(parents=True, exist_ok=True)
    
    def get_all_profiles(self) -> List[Profile]:
        """Get all available profiles"""
        profiles = []
        
        # Load built-in profiles
        for json_file in self.builtin_path.glob("*.json"):
            try:
                profile = self._load_profile(json_file)
                profiles.append(profile)
            except Exception as e:
                logger.error(f"Error loading profile {json_file}: {e}")
        
        # Load custom profiles
        for json_file in self.custom_path.glob("*.json"):
            try:
                profile = self._load_profile(json_file)
                profiles.append(profile)
            except Exception as e:
                logger.error(f"Error loading profile {json_file}: {e}")
        
        return profiles
    
    def get_profile(self, name: str) -> Optional[Profile]:
        """Get a specific profile by name"""
        # Check built-in first
        builtin_file = self.builtin_path / f"{name}.json"
        if builtin_file.exists():
            return self._load_profile(builtin_file)
        
        # Check custom
        custom_file = self.custom_path / f"{name}.json"
        if custom_file.exists():
            return self._load_profile(custom_file)
        
        return None
    
    def save_profile(self, profile: Profile, builtin: bool = False) -> bool:
        """Save a profile"""
        try:
            target_dir = self.builtin_path if builtin else self.custom_path
            file_path = target_dir / f"{profile.name}.json"
            
            profile_data = {
                "name": profile.name,
                "description": profile.description,
                "settings": profile.settings,
                "created_at": datetime.now().isoformat()
            }
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(profile_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved profile: {profile.name}")
            return True
        except Exception as e:
            logger.error(f"Error saving profile {profile.name}: {e}")
            return False
    
    def delete_profile(self, name: str) -> bool:
        """Delete a custom profile (cannot delete built-in)"""
        custom_file = self.custom_path / f"{name}.json"
        
        if not custom_file.exists():
            return False
        
        try:
            custom_file.unlink()
            logger.info(f"Deleted profile: {name}")
            return True
        except Exception as e:
            logger.error(f"Error deleting profile {name}: {e}")
            return False
    
    def export_profile(self, name: str) -> Optional[str]:
        """Export a profile as JSON string"""
        profile = self.get_profile(name)
        if not profile:
            return None
        
        return json.dumps({
            "name": profile.name,
            "description": profile.description,
            "settings": profile.settings
        }, indent=2)
    
    def import_profile(self, json_str: str) -> Optional[Profile]:
        """Import a profile from JSON string"""
        try:
            data = json.loads(json_str)
            profile = Profile(
                name=data["name"],
                description=data["description"],
                settings=data["settings"]
            )
            self.save_profile(profile, builtin=False)
            return profile
        except Exception as e:
            logger.error(f"Error importing profile: {e}")
            return None
    
    def _load_profile(self, file_path: Path) -> Profile:
        """Load a profile from file"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return Profile(
            name=data["name"],
            description=data["description"],
            settings=data["settings"],
            created_at=data.get("created_at")
        )
