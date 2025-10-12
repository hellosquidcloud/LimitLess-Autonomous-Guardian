from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel

from database import get_db
from models import User, UserPreferences, APIKey, Tool
from auth import get_current_user, get_password_hash, UserCreate, APIKeyCreate, UserPreferencesCreate
from initial_tools import INITIAL_TOOLS

router = APIRouter()

class OnboardingStatus(BaseModel):
    has_admin: bool
    has_ai_config: bool
    has_preferences: bool

@router.get("/status", response_model=OnboardingStatus)
async def get_onboarding_status(db: Session = Depends(get_db)):
    """Check the current onboarding status"""
    has_admin = db.query(User).filter(User.is_admin == True).first() is not None
    has_ai_config = db.query(APIKey).first() is not None
    has_preferences = db.query(UserPreferences).first() is not None
    
    return OnboardingStatus(
        has_admin=has_admin,
        has_ai_config=has_ai_config,
        has_preferences=has_preferences
    )

@router.post("/setup/admin")
async def setup_admin(user: UserCreate, db: Session = Depends(get_db)):
    """Set up the initial admin account"""
    if db.query(User).filter(User.is_admin == True).first():
        raise HTTPException(
            status_code=400,
            detail="Admin account already exists"
        )
    
    db_user = User(
        username=user.username,
        email=user.email,
        password_hash=get_password_hash(user.password),
        is_admin=True
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return {"message": "Admin account created successfully"}

@router.post("/setup/ai-config")
async def setup_ai_config(
    api_key: APIKeyCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Set up AI provider configuration"""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Only admin can configure AI providers"
        )
    
    # Hash the API key before storing
    db_api_key = APIKey(
        user_id=current_user.id,
        provider=api_key.provider,
        key_hash=get_password_hash(api_key.key)
    )
    db.add(db_api_key)
    db.commit()
    return {"message": f"{api_key.provider} API key configured successfully"}

@router.post("/setup/preferences")
async def setup_preferences(
    preferences: UserPreferencesCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Set up user preferences"""
    db_preferences = UserPreferences(
        user_id=current_user.id,
        theme=preferences.theme,
        default_music_folder=preferences.default_music_folder,
        default_download_folder=preferences.default_download_folder,
        custom_settings=preferences.custom_settings
    )
    db.add(db_preferences)
    db.commit()
    return {"message": "Preferences saved successfully"}

@router.post("/setup/initialize-tools")
async def initialize_tools(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Initialize the default MCP tools"""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Only admin can initialize tools"
        )
    
    for tool_data in INITIAL_TOOLS:
        db_tool = Tool(
            name=tool_data["name"],
            description=tool_data["description"],
            category=tool_data["category"],
            requires_auth=tool_data["requires_auth"],
            is_active=True
        )
        db.add(db_tool)
    
    db.commit()
    return {"message": f"Initialized {len(INITIAL_TOOLS)} tools successfully"}