from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import Tool
from auth import get_current_user, User
from pydantic import BaseModel

router = APIRouter()

class ToolResponse(BaseModel):
    id: int
    name: str
    description: str
    category: str
    is_active: bool
    requires_auth: bool

@router.get("", response_model=List[ToolResponse])
async def list_tools(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all available tools"""
    tools = db.query(Tool).all()
    return tools

@router.post("/{tool_id}/toggle")
async def toggle_tool(
    tool_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Toggle a tool's active status"""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Only administrators can toggle tools"
        )
    
    tool = db.query(Tool).filter(Tool.id == tool_id).first()
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
    
    tool.is_active = not tool.is_active
    db.commit()
    
    return {
        "id": tool.id,
        "name": tool.name,
        "is_active": tool.is_active
    }

@router.get("/categories")
async def list_categories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all tool categories"""
    categories = db.query(Tool.category).distinct().all()
    return [category[0] for category in categories]