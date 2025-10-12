from typing import List, Dict, Any
import google.generativeai as genai
from pydantic import BaseModel
import json

class WorkflowGenerator:
    def __init__(self, model: genai.GenerativeModel):
        self.model = model
        self.workflow_prompt = """
As an AI assistant, analyze the user query and generate a structured workflow using available tools.
Create a precise JSON workflow that includes:
1. Required tools
2. Step sequence
3. Parameter mappings
4. Error handling
5. Success conditions

Available tool categories and capabilities:
{tool_capabilities}

Generate a valid JSON workflow with the following structure:
{
    "workflow_name": "string",
    "description": "string",
    "steps": [
        {
            "tool_name": "string",
            "params": {},
            "condition": "string",
            "retry_config": {
                "max_retries": number,
                "retry_delay": number
            }
        }
    ],
    "required_context": [],
    "success_conditions": [],
    "error_handling": {
        "on_failure": "string",
        "fallback_steps": []
    }
}

User Query: """

    def _format_tool_capabilities(self, tools: List[Dict[str, Any]]) -> str:
        """Format tool information for the prompt"""
        categories = {}
        for tool in tools:
            if tool["category"] not in categories:
                categories[tool["category"]] = []
            categories[tool["category"]].append({
                "name": tool["name"],
                "description": tool["description"]
            })
        
        formatted = ""
        for category, tools in categories.items():
            formatted += f"\n{category.upper()}:\n"
            for tool in tools:
                formatted += f"- {tool['name']}: {tool['description']}\n"
        
        return formatted

    async def generate_workflow(self, query: str, available_tools: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate a workflow based on the user query"""
        tool_capabilities = self._format_tool_capabilities(available_tools)
        full_prompt = f"{self.workflow_prompt}{tool_capabilities}\n\n{query}"
        
        try:
            response = self.model.generate_content(full_prompt)
            workflow_json = response.text
            
            # Extract JSON from response if needed
            if "```json" in workflow_json:
                workflow_json = workflow_json.split("```json")[1].split("```")[0]
            
            workflow = json.loads(workflow_json)
            
            # Validate workflow structure
            self._validate_workflow(workflow, available_tools)
            
            return workflow
        except Exception as e:
            raise ValueError(f"Failed to generate workflow: {str(e)}")
    
    def _validate_workflow(self, workflow: Dict[str, Any], available_tools: List[Dict[str, Any]]) -> None:
        """Validate the generated workflow structure"""
        required_fields = ["workflow_name", "description", "steps"]
        for field in required_fields:
            if field not in workflow:
                raise ValueError(f"Missing required field: {field}")
        
        available_tool_names = [tool["name"] for tool in available_tools]
        
        for step in workflow["steps"]:
            if "tool_name" not in step:
                raise ValueError("Missing tool_name in workflow step")
            
            if step["tool_name"] not in available_tool_names:
                raise ValueError(f"Unknown tool: {step['tool_name']}")
            
            if "params" not in step:
                raise ValueError(f"Missing params for tool: {step['tool_name']}")
            
            # Validate parameter references
            for param_value in step["params"].values():
                if isinstance(param_value, str) and param_value.startswith("{") and param_value.endswith("}"):
                    var_name = param_value[1:-1]
                    if "." in var_name:
                        prefix = var_name.split(".")[0]
                        if prefix not in ["user_query", "context", "previous_step"]:
                            raise ValueError(f"Invalid parameter reference: {param_value}")

class WorkflowParser:
    def __init__(self):
        self.context_variables = {
            "user_query": str,
            "context": dict,
            "previous_step": dict
        }
    
    def parse_condition(self, condition: str) -> bool:
        """Parse and validate a condition string"""
        allowed_operators = ["==", "!=", ">", "<", ">=", "<=", "in", "not in"]
        allowed_functions = ["len", "bool", "int", "str"]
        
        # Simple validation - in production, use a proper expression parser
        for op in allowed_operators:
            if op in condition:
                parts = condition.split(op)
                if len(parts) == 2:
                    return True
        
        return False
    
    def parse_parameter_reference(self, param_value: str) -> str:
        """Parse and validate a parameter reference"""
        if not (param_value.startswith("{") and param_value.endswith("}")):
            return param_value
        
        var_path = param_value[1:-1]
        parts = var_path.split(".")
        
        if parts[0] not in self.context_variables:
            raise ValueError(f"Unknown context variable: {parts[0]}")
        
        return f"context.get_variable('{var_path}')"