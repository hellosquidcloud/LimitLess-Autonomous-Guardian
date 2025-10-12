@app.websocket("/ws/chat/{user_id}")
async def chat_websocket(websocket: WebSocket, user_id: int):
    await manager.connect(websocket, user_id)
    try:
        while True:
            data = await websocket.receive_json()
            
            if data["type"] == "query":
                # Process query asynchronously
                asyncio.create_task(process_query_ws(data["query"], data.get("context", {}), user_id))
            
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)

async def process_query_ws(query: str, context: Dict[str, Any], user_id: int):
    """Process a query received through WebSocket"""
    try:
        db = next(get_db())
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

        # Send acknowledgment
        await manager.send_personal_message(
            {
                "type": "processing",
                "message": "Generating workflow..."
            },
            user_id
        )

        # Generate workflow
        workflow = await workflow_generator.generate_workflow(query, tools_list)

        await manager.send_personal_message(
            {
                "type": "workflow_generated",
                "workflow": {
                    "name": workflow["workflow_name"],
                    "description": workflow["description"],
                    "steps": len(workflow["steps"])
                }
            },
            user_id
        )

        # Execute workflow
        for i, step in enumerate(workflow["steps"]):
            await manager.send_personal_message(
                {
                    "type": "step_started",
                    "step": i + 1,
                    "total_steps": len(workflow["steps"]),
                    "tool": step["tool_name"]
                },
                user_id
            )

            # Check if step requires remote execution
            tool = db.query(Tool).filter(Tool.name == step["tool_name"]).first()
            if tool.requires_remote:
                # Find an available runner for this tool
                for machine_id, runner_ws in manager.active_runners.items():
                    try:
                        await runner_ws.send_json({
                            "type": "execute_tool",
                            "tool": step["tool_name"],
                            "params": step["params"],
                            "execution_id": f"{workflow['workflow_name']}_step_{i}"
                        })
                        # Wait for result (implemented in runner.py)
                        break
                    except:
                        continue
            else:
                # Execute locally
                result = await workflow_engine.execute_step(step, {
                    "user_query": query,
                    "context": context,
                    "user_id": user_id
                })

                await manager.send_personal_message(
                    {
                        "type": "step_completed",
                        "step": i + 1,
                        "result": result
                    },
                    user_id
                )

        # Generate final response
        response = model.generate_content(f"""
User Query: {query}
Executed Workflow: {workflow['workflow_name']}
Results: {workflow_result['results']}

Generate a natural, helpful response explaining what was done and the results.
""")

        await manager.send_personal_message(
            {
                "type": "completed",
                "response": response.text,
                "workflow": {
                    "name": workflow["workflow_name"],
                    "description": workflow["description"]
                }
            },
            user_id
        )

    except Exception as e:
        await manager.send_personal_message(
            {
                "type": "error",
                "message": str(e)
            },
            user_id
        )