from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class AccountInfo(BaseModel):
    """Account identification and basic info"""
    uid: int
    character_uid: int
    fpid: str
    name: str = ""
    alliance: str = ""
    power: int = 0
    castle_level: int = 0
    kingdom: int = 0
    
    
class CharacterInfo(BaseModel):
    """Character details from characterRotation"""
    uid: int
    name: str
    abbr: str = ""
    stoveLv: int
    kid: int
    power: int
    lastUpdated: str


class AutomationSettings(BaseModel):
    """Subset of automation settings - can be expanded"""
    # Connection
    autoConnect: bool = True
    autoReconnect: bool = True
    
    # Training
    autoTrain: bool = True
    trainingStrategy: int = Field(1, ge=0, le=2)  # 0=promote, 1=highest, 2=target tier
    trainInfantry: bool = True
    trainCavalry: bool = True
    trainArcher: bool = True
    trainMaxQuantity: bool = True
    useBackpackResourcesForTraining: bool = False
    useSpeedups: bool = False
    
    # Gathering
    autoGather: bool = True
    maxMarches: int = Field(3, ge=1, le=5)
    minGatherLevel: int = Field(7, ge=1, le=9)
    maxGatherLevel: int = Field(8, ge=1, le=9)
    preferAllianceTerritory: bool = True
    gatherFood: bool = True
    gatherWood: bool = True
    gatherIron: bool = True
    gatherStone: bool = True
    gatherGems: bool = False
    gatherFoodPriority: int = Field(1, ge=1, le=4)
    gatherWoodPriority: int = Field(2, ge=1, le=4)
    gatherIronPriority: int = Field(3, ge=1, le=4)
    gatherStonePriority: int = Field(4, ge=1, le=4)
    
    # Building
    autoUpgradeBuildings: bool = True
    buildingStrategy: int = Field(2, ge=0, le=2)
    focusBuildingId: int = 301  # Castle
    useResourceBags: bool = True
    useBuildingSpeedups: bool = False
    
    # Research
    autoResearch: bool = True
    autoResearchEconomy: bool = True
    autoResearchMilitary: bool = False
    autoResearchDevelopment: bool = True
    
    # Auto Claims
    autoDailyQuests: bool = True
    autoChapterQuests: bool = True
    autoGrowthQuests: bool = True
    autoRadarClaim: bool = True
    autoClaimChest: bool = True
    autoClaimOnlineRewards: bool = True
    
    # Alliance
    autoAllianceHelp: bool = True
    autoAllianceDonate: bool = True
    
    # Arena
    autoArena: bool = True
    arenaOnlyAttackWeaker: bool = True
    
    # Combat
    autoJoinRallies: bool = True
    autoRecallOnAttack: bool = True
    autoShieldOnCityAttack: bool = True
    
    class Config:
        extra = "allow"  # Allow additional fields we don't explicitly define


class Profile(BaseModel):
    """Configuration profile"""
    name: str
    description: str
    settings: Dict[str, Any]
    created_at: Optional[datetime] = None
    
    
class BulkUpdateRequest(BaseModel):
    """Request to update multiple accounts"""
    account_uids: List[int]
    settings: Dict[str, Any]
    create_backup: bool = True


class ProfileApplyRequest(BaseModel):
    """Request to apply a profile to accounts"""
    account_uids: List[int]
    profile_name: str
    create_backup: bool = True


class TrainingConfig(BaseModel):
    """Training-specific configuration"""
    enabled: bool
    strategy: int = Field(1, ge=0, le=2)
    train_infantry: bool = True
    train_cavalry: bool = True
    train_archer: bool = True
    use_resource_bags: bool = False
    use_speedups: bool = False
    max_quantity: bool = True


class GatheringConfig(BaseModel):
    """Gathering-specific configuration"""
    enabled: bool
    max_marches: int = Field(3, ge=1, le=5)
    min_level: int = Field(7, ge=1, le=9)
    max_level: int = Field(8, ge=1, le=9)
    alliance_territory: bool = True
    resource_priorities: Dict[str, int] = Field(
        default={
            "food": 1,
            "wood": 2,
            "iron": 3,
            "stone": 4
        }
    )
    include_gems: bool = False


class QuickActionRequest(BaseModel):
    """Quick enable/disable actions"""
    account_uids: List[int]
    action: str  # "training", "gathering", "building", "arena"
    enabled: bool
    create_backup: bool = True
