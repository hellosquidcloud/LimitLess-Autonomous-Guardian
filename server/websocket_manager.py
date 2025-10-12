from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, Set, Any
import json
import asyncio
from datetime import datetime

class ConnectionManager:
    def __init__(self):
        # Store active connections by user_id
        self.active_connections: Dict[int, Set[WebSocket]] = {}
        # Store active runners by machine_id
        self.active_runners: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, user_id: int):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        self.active_connections[user_id].add(websocket)
    
    async def connect_runner(self, websocket: WebSocket, machine_id: str):
        await websocket.accept()
        self.active_runners[machine_id] = websocket
    
    def disconnect(self, websocket: WebSocket, user_id: int):
        self.active_connections[user_id].remove(websocket)
        if not self.active_connections[user_id]:
            del self.active_connections[user_id]
    
    def disconnect_runner(self, machine_id: str):
        if machine_id in self.active_runners:
            del self.active_runners[machine_id]
    
    async def send_personal_message(self, message: Dict[str, Any], user_id: int):
        if user_id in self.active_connections:
            dead_connections = set()
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(message)
                except WebSocketDisconnect:
                    dead_connections.add(connection)
            
            # Clean up dead connections
            for dead in dead_connections:
                self.active_connections[user_id].remove(dead)
    
    async def send_to_runner(self, message: Dict[str, Any], machine_id: str):
        if machine_id in self.active_runners:
            try:
                await self.active_runners[machine_id].send_json(message)
                return True
            except WebSocketDisconnect:
                self.disconnect_runner(machine_id)
                return False
        return False
    
    async def broadcast_system_message(self, message: str):
        """Broadcast a system message to all connected users"""
        for user_connections in self.active_connections.values():
            for connection in user_connections:
                try:
                    await connection.send_json({
                        "type": "system",
                        "message": message,
                        "timestamp": datetime.utcnow().isoformat()
                    })
                except WebSocketDisconnect:
                    continue

manager = ConnectionManager()