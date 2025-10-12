#!/usr/bin/env python3
import asyncio
import websockets
import json
import argparse
import sys
import os
import signal
import logging
from datetime import datetime
import importlib.util
import subprocess
from typing import Dict, Any, List, Optional

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class ToolExecutor:
    def __init__(self, tools_dir: str):
        self.tools_dir = tools_dir
        self.loaded_tools: Dict[str, Any] = {}
    
    async def load_tool(self, tool_name: str) -> bool:
        """Load a tool module dynamically"""
        if tool_name in self.loaded_tools:
            return True
        
        try:
            # Look for Python implementation first
            py_path = os.path.join(self.tools_dir, 'python', f'{tool_name}.py')
            if os.path.exists(py_path):
                spec = importlib.util.spec_from_file_location(tool_name, py_path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                tool_class = getattr(module, f"{tool_name.title()}Tool")
                self.loaded_tools[tool_name] = tool_class()
                return True
            
            # Look for TypeScript implementation
            ts_path = os.path.join(self.tools_dir, 'typescript', f'{tool_name}.ts')
            if os.path.exists(ts_path):
                # For TypeScript tools, we'll use a Node.js subprocess
                self.loaded_tools[tool_name] = {
                    "type": "typescript",
                    "path": ts_path
                }
                return True
            
            return False
        except Exception as e:
            logging.error(f"Failed to load tool {tool_name}: {e}")
            return False
    
    async def execute_tool(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool with given parameters"""
        if tool_name not in self.loaded_tools:
            if not await self.load_tool(tool_name):
                raise ValueError(f"Tool {tool_name} not found")
        
        tool = self.loaded_tools[tool_name]
        try:
            if isinstance(tool, dict) and tool["type"] == "typescript":
                # Execute TypeScript tool via Node.js
                process = await asyncio.create_subprocess_exec(
                    'node',
                    '-r', 'ts-node/register',
                    tool["path"],
                    json.dumps(params),
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                stdout, stderr = await process.communicate()
                if process.returncode != 0:
                    raise RuntimeError(f"Tool execution failed: {stderr.decode()}")
                return json.loads(stdout.decode())
            else:
                # Execute Python tool directly
                return await tool.execute(params)
        except Exception as e:
            logging.error(f"Tool execution failed: {e}")
            raise

class RunnerClient:
    def __init__(self, server_url: str, machine_id: str, token: str, tools_dir: str):
        self.server_url = server_url
        self.machine_id = machine_id
        self.token = token
        self.tool_executor = ToolExecutor(tools_dir)
        self.websocket = None
        self.running = True
    
    def stop(self):
        self.running = False
    
    async def heartbeat(self):
        """Send periodic heartbeats to the server"""
        while self.running and self.websocket:
            try:
                await self.websocket.send(json.dumps({
                    "type": "heartbeat",
                    "timestamp": datetime.utcnow().isoformat()
                }))
                await asyncio.sleep(30)  # Send heartbeat every 30 seconds
            except Exception as e:
                logging.error(f"Heartbeat failed: {e}")
                break
    
    async def handle_message(self, message: Dict[str, Any]):
        """Handle incoming messages from the server"""
        if message["type"] == "execute_tool":
            tool_name = message["tool"]
            params = message["params"]
            
            try:
                result = await self.tool_executor.execute_tool(tool_name, params)
                await self.websocket.send(json.dumps({
                    "type": "tool_result",
                    "tool": tool_name,
                    "result": result,
                    "execution_id": message.get("execution_id")
                }))
            except Exception as e:
                await self.websocket.send(json.dumps({
                    "type": "tool_error",
                    "tool": tool_name,
                    "error": str(e),
                    "execution_id": message.get("execution_id")
                }))
    
    async def connect(self):
        """Connect to the server and handle messages"""
        ws_url = f"{self.server_url}/runner/ws/{self.machine_id}?token={self.token}"
        
        while self.running:
            try:
                async with websockets.connect(ws_url) as websocket:
                    self.websocket = websocket
                    logging.info("Connected to server")
                    
                    # Start heartbeat task
                    heartbeat_task = asyncio.create_task(self.heartbeat())
                    
                    while self.running:
                        try:
                            message = await websocket.recv()
                            data = json.loads(message)
                            await self.handle_message(data)
                        except websockets.ConnectionClosed:
                            break
                        except json.JSONDecodeError:
                            logging.error("Received invalid JSON")
                            continue
                        except Exception as e:
                            logging.error(f"Error handling message: {e}")
                            continue
                    
                    heartbeat_task.cancel()
                    
            except Exception as e:
                logging.error(f"Connection error: {e}")
                if self.running:
                    await asyncio.sleep(5)  # Wait before reconnecting
            
            self.websocket = None

def main():
    parser = argparse.ArgumentParser(description="LAG Runner Client")
    parser.add_argument("--server", required=True, help="WebSocket server URL")
    parser.add_argument("--machine-id", required=True, help="Machine ID from registration")
    parser.add_argument("--token", required=True, help="Authentication token")
    parser.add_argument("--tools-dir", required=True, help="Directory containing tool implementations")
    
    args = parser.parse_args()
    
    client = RunnerClient(
        args.server,
        args.machine_id,
        args.token,
        args.tools_dir
    )
    
    def signal_handler(sig, frame):
        logging.info("Shutting down...")
        client.stop()
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    asyncio.get_event_loop().run_until_complete(client.connect())

if __name__ == "__main__":
    main()