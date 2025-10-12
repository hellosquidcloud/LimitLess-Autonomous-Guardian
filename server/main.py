from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import google.generativeai as genai
from pydantic import BaseModel
from typing import List, Dict, Any
import os
from dotenv import load_dotenv
import asyncio
import json

from database import init_db, get_db
from auth import auth_router, create_initial_admin
from routers import onboarding, runner, tools
from workflow_engine import WorkflowEngine
from workflow_parser import WorkflowGenerator
from websocket_manager import manager
from models import Tool, User

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(title="LAG - LimitLess Autonomous Guardian", description="AI-powered system automation and control")

# Configure CORS
origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router, prefix="/auth", tags=["authentication"])
app.include_router(onboarding.router, prefix="/onboarding", tags=["onboarding"])
app.include_router(tools.router, prefix="/api/tools", tags=["tools"])
app.include_router(runner.router, prefix="/runner", tags=["runner"])

# Configure Gemini
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
model = genai.GenerativeModel('gemini-pro')

class UserQuery(BaseModel):
    query: str
    context: Dict[str, Any] = {}

@app.on_event("startup")
async def startup_event():
    # Initialize database
    init_db()
    
    # Create initial admin user if needed
    db = next(get_db())
    create_initial_admin(db)

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/api/chat")
async def process_query(
    user_query: UserQuery,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        # Get available tools
        available_tools = db.query(Tool).filter(Tool.is_active == True).all()
        tools_list = [
            {
                "name": tool.name,
                "description": tool.description,
                "category": tool.category
            }
            for tool in available_tools
        ]

        # Initialize workflow generator and engine
        workflow_generator = WorkflowGenerator(model)
        workflow_engine = WorkflowEngine(db)

        # Generate workflow based on user query
        workflow = await workflow_generator.generate_workflow(
            user_query.query,
            tools_list
        )

        # Execute the workflow
        workflow_result = await workflow_engine.execute_workflow(
            workflow["steps"],
            initial_context={
                "user_query": user_query.query,
                "user_context": user_query.context,
                "user_id": current_user.id,
                "workflow_name": workflow["workflow_name"]
            }
        )

        # Generate natural language response
        response_prompt = f"""
User Query: {user_query.query}
Executed Workflow: {workflow['workflow_name']}
Results: {workflow_result['results']}

Generate a natural, helpful response explaining what was done and the results.
"""
        response = model.generate_content(response_prompt)
        
        return {
            "response": response.text,
            "workflow": {
                "name": workflow["workflow_name"],
                "description": workflow["description"]
            },
            "actions_taken": workflow_result["history"],
            "context_updated": workflow_result["context"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)