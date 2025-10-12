from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

class MCPTool(ABC):
    """Base class for all MCP tools"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    @abstractmethod
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the tool with given parameters"""
        pass
    
    @abstractmethod
    def get_schema(self) -> Dict[str, Any]:
        """Return the JSON schema for the tool's parameters"""
        pass
    
    def validate_params(self, params: Dict[str, Any]) -> bool:
        """Validate the parameters against the schema"""
        # Implementation will be added
        pass