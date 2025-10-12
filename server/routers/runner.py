from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any
import json
import asyncio
import uuid
from datetime import datetime, timedelta
import hmac
import hashlib

from database import get_db
from models import User, Tool
from auth import get_current_user
from websocket_manager import manager

router = APIRouter()

class RunnerSession:
    def __init__(self, machine_id: str, user_id: int, allowed_tools: list):
        self.machine_id = machine_id
        self.user_id = user_id
        self.allowed_tools = set(allowed_tools)
        self.start_time = datetime.utcnow()
        self.last_heartbeat = self.start_time
        self.is_active = True

class RunnerManager:
    def __init__(self):
        self.sessions: Dict[str, RunnerSession] = {}
        self.secret_key = "your-secret-key"  # In production, use environment variable
    
    def create_session(self, user_id: int, allowed_tools: list) -> str:
        """Create a new runner session and return the machine_id"""
        machine_id = str(uuid.uuid4())
        self.sessions[machine_id] = RunnerSession(machine_id, user_id, allowed_tools)
        return machine_id
    
    def validate_token(self, token: str, machine_id: str) -> bool:
        """Validate the runner's authentication token"""
        try:
            timestamp = token.split('.')[0]
            provided_signature = token.split('.')[1]
            message = f"{machine_id}:{timestamp}"
            expected_signature = hmac.new(
                self.secret_key.encode(),
                message.encode(),
                hashlib.sha256
            ).hexdigest()
            
            # Check if token is not expired (valid for 1 hour)
            token_time = datetime.fromtimestamp(float(timestamp))
            if datetime.utcnow() - token_time > timedelta(hours=1):
                return False
            
            return hmac.compare_digest(provided_signature, expected_signature)
        except:
            return False
    
    def update_heartbeat(self, machine_id: str):
        """Update the last heartbeat time for a session"""
        if machine_id in self.sessions:
            self.sessions[machine_id].last_heartbeat = datetime.utcnow()
    
    def cleanup_inactive_sessions(self):
        """Remove sessions that haven't sent a heartbeat in 5 minutes"""
        current_time = datetime.utcnow()
        inactive = [
            mid for mid, session in self.sessions.items()
            if current_time - session.last_heartbeat > timedelta(minutes=5)
        ]
        for mid in inactive:
            del self.sessions[mid]

runner_manager = RunnerManager()

@router.post("/register")
async def register_runner(
    allowed_tools: list,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Register a new runner and get connection details"""
    # Verify tools exist and user has permission
    for tool_name in allowed_tools:
        tool = db.query(Tool).filter(Tool.name == tool_name).first()
        if not tool:
            raise HTTPException(status_code=400, detail=f"Tool {tool_name} not found")
        if tool.requires_auth and not current_user.is_admin:
            raise HTTPException(
                status_code=403,
                detail=f"Tool {tool_name} requires admin privileges"
            )
    
    machine_id = runner_manager.create_session(current_user.id, allowed_tools)
    timestamp = str(int(datetime.utcnow().timestamp()))
    message = f"{machine_id}:{timestamp}"
    signature = hmac.new(
        runner_manager.secret_key.encode(),
        message.encode(),
        hashlib.sha256
    ).hexdigest()
    
    return {
        "machine_id": machine_id,
        "token": f"{timestamp}.{signature}",
        "websocket_url": f"/runner/ws/{machine_id}"
    }

@router.websocket("/ws/{machine_id}")
async def runner_websocket(
    websocket: WebSocket,
    machine_id: str,
    token: str,
    db: Session = Depends(get_db)
):
    """WebSocket endpoint for runner connections"""
    if not runner_manager.validate_token(token, machine_id):
        await websocket.close(code=4001)  # Authentication failed
        return
    
    session = runner_manager.sessions.get(machine_id)
    if not session:
        await websocket.close(code=4002)  # Session not found
        return
    
    await manager.connect_runner(websocket, machine_id)
    
    try:
        while True:
            data = await websocket.receive_json()
            
            if data["type"] == "heartbeat":
                runner_manager.update_heartbeat(machine_id)
                await websocket.send_json({"type": "heartbeat_ack"})
                continue
            
            if data["type"] == "tool_result":
                # Notify the user about tool execution results
                await manager.send_personal_message(
                    {
                        "type": "tool_result",
                        "tool": data["tool"],
                        "result": data["result"],
                        "timestamp": datetime.utcnow().isoformat()
                    },
                    session.user_id
                )
    except WebSocketDisconnect:
        manager.disconnect_runner(machine_id)
    finally:
        if machine_id in runner_manager.sessions:
            del runner_manager.sessions[machine_id]

# Background task to cleanup inactive sessions
async def cleanup_sessions():
    while True:
        runner_manager.cleanup_inactive_sessions()
        await asyncio.sleep(300)  # Run every 5 minutes

# Start cleanup task when the application starts
@router.on_event("startup")
async def start_cleanup():
    asyncio.create_task(cleanup_sessions())