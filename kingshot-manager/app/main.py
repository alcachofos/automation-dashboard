from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import yaml
import logging
from typing import List, Dict, Any

from app.models import (
    AccountInfo, Profile, BulkUpdateRequest, ProfileApplyRequest,
    TrainingConfig, GatheringConfig, QuickActionRequest
)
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

# Initialize FastAPI app
app = FastAPI(
    title="Kingshot Bot Manager",
    description="Manage multiple Kingshot bot accounts with ease",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files
static_path = Path("static")
static_path.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")


# ==================== ACCOUNT ENDPOINTS ====================

@app.get("/api/accounts", response_model=List[AccountInfo])
async def get_accounts():
    """Get all accounts"""
    try:
        accounts = account_manager.get_all_accounts()
        return accounts
    except Exception as e:
        logger.error(f"Error getting accounts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/accounts/{uid}")
async def get_account(uid: int):
    """Get specific account details"""
    account = account_manager.get_account(uid)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return account


@app.post("/api/accounts/update")
async def update_accounts(request: BulkUpdateRequest):
    """Update multiple accounts with same settings"""
    try:
        results = account_manager.update_multiple_accounts(
            uids=request.account_uids,
            settings=request.settings,
            create_backup=request.create_backup
        )
        
        success_count = sum(1 for success in results.values() if success)
        
        return {
            "success": True,
            "updated": success_count,
            "total": len(request.account_uids),
            "results": results
        }
    except Exception as e:
        logger.error(f"Error updating accounts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== QUICK ACTIONS ====================

@app.post("/api/quick-action")
async def quick_action(request: QuickActionRequest):
    """Quick enable/disable actions"""
    action_map = {
        "training": "autoTrain",
        "gathering": "autoGather",
        "building": "autoBuild",
        "arena": "autoArena",
        "research": "autoResearch"
    }
    
    if request.action not in action_map:
        raise HTTPException(status_code=400, detail=f"Unknown action: {request.action}")
    
    setting_key = action_map[request.action]
    settings = {setting_key: request.enabled}
    
    try:
        results = account_manager.update_multiple_accounts(
            uids=request.account_uids,
            settings=settings,
            create_backup=request.create_backup
        )
        
        return {
            "success": True,
            "action": request.action,
            "enabled": request.enabled,
            "results": results
        }
    except Exception as e:
        logger.error(f"Error performing quick action: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/training/update")
async def update_training(account_uids: List[int], config: TrainingConfig):
    """Update training configuration"""
    settings = {
        "autoTrain": config.enabled,
        "trainingStrategy": config.strategy,
        "trainInfantry": config.train_infantry,
        "trainCavalry": config.train_cavalry,
        "trainArcher": config.train_archer,
        "useBackpackResourcesForTraining": config.use_resource_bags,
        "useSpeedups": config.use_speedups,
        "trainMaxQuantity": config.max_quantity
    }
    
    try:
        results = account_manager.update_multiple_accounts(
            uids=account_uids,
            settings=settings,
            create_backup=True
        )
        return {"success": True, "results": results}
    except Exception as e:
        logger.error(f"Error updating training: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/gathering/update")
async def update_gathering(account_uids: List[int], config: GatheringConfig):
    """Update gathering configuration"""
    settings = {
        "autoGather": config.enabled,
        "maxMarches": config.max_marches,
        "minGatherLevel": config.min_level,
        "maxGatherLevel": config.max_level,
        "preferAllianceTerritory": config.alliance_territory,
        "gatherFood": "food" in config.resource_priorities,
        "gatherWood": "wood" in config.resource_priorities,
        "gatherIron": "iron" in config.resource_priorities,
        "gatherStone": "stone" in config.resource_priorities,
        "gatherGems": config.include_gems,
        "gatherFoodPriority": config.resource_priorities.get("food", 1),
        "gatherWoodPriority": config.resource_priorities.get("wood", 2),
        "gatherIronPriority": config.resource_priorities.get("iron", 3),
        "gatherStonePriority": config.resource_priorities.get("stone", 4)
    }
    
    try:
        results = account_manager.update_multiple_accounts(
            uids=account_uids,
            settings=settings,
            create_backup=True
        )
        return {"success": True, "results": results}
    except Exception as e:
        logger.error(f"Error updating gathering: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== PROFILE ENDPOINTS ====================

@app.get("/api/profiles", response_model=List[Profile])
async def get_profiles():
    """Get all available profiles"""
    try:
        profiles = profile_manager.get_all_profiles()
        return profiles
    except Exception as e:
        logger.error(f"Error getting profiles: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/profiles/{name}", response_model=Profile)
async def get_profile(name: str):
    """Get specific profile"""
    profile = profile_manager.get_profile(name)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@app.post("/api/profiles/apply")
async def apply_profile(request: ProfileApplyRequest):
    """Apply a profile to selected accounts"""
    profile = profile_manager.get_profile(request.profile_name)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    try:
        results = account_manager.update_multiple_accounts(
            uids=request.account_uids,
            settings=profile.settings,
            create_backup=request.create_backup
        )
        
        return {
            "success": True,
            "profile": request.profile_name,
            "results": results
        }
    except Exception as e:
        logger.error(f"Error applying profile: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/profiles/save")
async def save_profile(profile: Profile):
    """Save a new custom profile"""
    try:
        success = profile_manager.save_profile(profile, builtin=False)
        if success:
            return {"success": True, "message": "Profile saved"}
        else:
            raise HTTPException(status_code=500, detail="Failed to save profile")
    except Exception as e:
        logger.error(f"Error saving profile: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/profiles/{name}")
async def delete_profile(name: str):
    """Delete a custom profile"""
    try:
        success = profile_manager.delete_profile(name)
        if success:
            return {"success": True, "message": "Profile deleted"}
        else:
            raise HTTPException(status_code=404, detail="Profile not found or cannot be deleted")
    except Exception as e:
        logger.error(f"Error deleting profile: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== BACKUP ENDPOINTS ====================

@app.get("/api/backups")
async def list_backups():
    """List all backups"""
    try:
        backups = account_manager.list_backups()
        return {"backups": backups}
    except Exception as e:
        logger.error(f"Error listing backups: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/backups/create")
async def create_backup(account_uids: List[int] = None):
    """Create a new backup"""
    try:
        backup_path = account_manager.create_backup(account_uids)
        return {
            "success": True,
            "backup_path": backup_path,
            "message": "Backup created successfully"
        }
    except Exception as e:
        logger.error(f"Error creating backup: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/backups/restore/{backup_name}")
async def restore_backup(backup_name: str):
    """Restore from a backup"""
    try:
        success = account_manager.restore_backup(backup_name)
        if success:
            return {"success": True, "message": "Backup restored"}
        else:
            raise HTTPException(status_code=404, detail="Backup not found")
    except Exception as e:
        logger.error(f"Error restoring backup: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== UTILITY ENDPOINTS ====================

@app.get("/api/status")
async def get_status():
    """Get system status"""
    try:
        accounts = account_manager.get_all_accounts()
        profiles = profile_manager.get_all_profiles()
        backups = account_manager.list_backups()
        
        return {
            "status": "online",
            "accounts_count": len(accounts),
            "profiles_count": len(profiles),
            "backups_count": len(backups),
            "accounts_path": config["ACCOUNTS_PATH"],
            "version": "1.0.0"
        }
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        return {"status": "error", "message": str(e)}


# ==================== WEB INTERFACE ====================

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the web dashboard"""
    index_file = Path("static/index.html")
    if index_file.exists():
        return FileResponse(index_file)
    else:
        return HTMLResponse(
            content="<h1>Kingshot Bot Manager</h1><p>Web interface not found. Please run the deployment script.</p>",
            status_code=500
        )


# ==================== STARTUP/SHUTDOWN ====================

@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    logger.info("=== Kingshot Bot Manager Starting ===")
    logger.info(f"Accounts path: {config['ACCOUNTS_PATH']}")
    logger.info(f"Profiles path: {config['PROFILES_PATH']}")
    logger.info(f"Backups path: {config['BACKUPS_PATH']}")
    
    # Cleanup old backups
    account_manager.cleanup_old_backups(keep_count=config.get("MAX_BACKUPS", 30))
    
    logger.info("=== Startup Complete ===")


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    logger.info("=== Kingshot Bot Manager Shutting Down ===")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=config.get("HOST", "0.0.0.0"),
        port=config.get("PORT", 8080),
        log_level="info"
    )
