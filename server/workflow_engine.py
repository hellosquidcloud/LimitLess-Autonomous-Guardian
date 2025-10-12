from typing import List, Dict, Any, Optional
from pydantic import BaseModel
import importlib
import os
from sqlalchemy.orm import Session

class WorkflowStep(BaseModel):
    tool_name: str
    params: Dict[str, Any]
    condition: Optional[str] = None
    retry_config: Optional[Dict[str, Any]] = None

class WorkflowContext:
    def __init__(self):
        self.variables: Dict[str, Any] = {}
        self.history: List[Dict[str, Any]] = []
    
    def set_variable(self, name: str, value: Any):
        self.variables[name] = value
    
    def get_variable(self, name: str) -> Any:
        return self.variables.get(name)
    
    def add_to_history(self, step_result: Dict[str, Any]):
        self.history.append(step_result)

class WorkflowEngine:
    def __init__(self, db: Session):
        self.db = db
        self.tools_cache = {}
    
    async def load_tool(self, tool_name: str):
        """Load a tool instance by name"""
        if tool_name in self.tools_cache:
            return self.tools_cache[tool_name]
        
        # Get tool info from database
        tool_record = self.db.query(Tool).filter(Tool.name == tool_name).first()
        if not tool_record or not tool_record.is_active:
            raise ValueError(f"Tool {tool_name} not found or inactive")
        
        # Determine if it's a Python or TypeScript tool
        if tool_record.implementation_path.endswith('.py'):
            module_path = tool_record.implementation_path.replace('/', '.').rstrip('.py')
            module = importlib.import_module(module_path)
            tool_class = getattr(module, f"{tool_name.title()}Tool")
            tool_instance = tool_class()
        else:
            # For TypeScript tools, we'll need to use a different loading mechanism
            # This could be through a Node.js subprocess or API call
            raise NotImplementedError("TypeScript tool loading not implemented yet")
        
        self.tools_cache[tool_name] = tool_instance
        return tool_instance
    
    def evaluate_condition(self, condition: str, context: WorkflowContext) -> bool:
        """Evaluate a condition using the workflow context"""
        if not condition:
            return True
        
        # Create a safe evaluation environment with context variables
        env = {
            'context': context.variables,
            'history': context.history
        }
        
        try:
            return eval(condition, {'__builtins__': {}}, env)
        except Exception as e:
            print(f"Error evaluating condition: {e}")
            return False
    
    async def execute_step(self, step: WorkflowStep, context: WorkflowContext):
        """Execute a single workflow step"""
        # Check step condition
        if not self.evaluate_condition(step.condition, context):
            return {'skipped': True, 'reason': 'Condition not met'}
        
        # Load and validate tool
        tool = await self.load_tool(step.tool_name)
        
        # Replace parameter templates with context values
        processed_params = {}
        for key, value in step.params.items():
            if isinstance(value, str) and value.startswith('{') and value.endswith('}'):
                var_name = value[1:-1]
                processed_params[key] = context.get_variable(var_name)
            else:
                processed_params[key] = value
        
        # Execute tool with retry logic if configured
        max_retries = step.retry_config.get('max_retries', 0) if step.retry_config else 0
        retry_count = 0
        
        while True:
            try:
                result = await tool.execute(processed_params)
                context.add_to_history({
                    'tool': step.tool_name,
                    'params': processed_params,
                    'result': result,
                    'success': True
                })
                return result
            except Exception as e:
                retry_count += 1
                if retry_count > max_retries:
                    error_result = {
                        'error': str(e),
                        'tool': step.tool_name,
                        'params': processed_params,
                        'success': False
                    }
                    context.add_to_history(error_result)
                    raise
    
    async def execute_workflow(self, workflow_steps: List[WorkflowStep], initial_context: Dict[str, Any] = None):
        """Execute a complete workflow"""
        context = WorkflowContext()
        if initial_context:
            for key, value in initial_context.items():
                context.set_variable(key, value)
        
        results = []
        for step in workflow_steps:
            try:
                result = await self.execute_step(step, context)
                results.append(result)
            except Exception as e:
                print(f"Workflow step failed: {e}")
                break
        
        return {
            'success': len(results) == len(workflow_steps),
            'results': results,
            'context': context.variables,
            'history': context.history
        }