from abc import ABC, abstractmethod
from typing import Dict, Any
import aiofiles
import os

class FileScannerTool:
    def __init__(self):
        self.name = "file_scanner"
        self.description = "Scans directories for files matching specific patterns or content"
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Scan for files based on provided parameters
        
        params:
        - path: str - Directory path to scan
        - pattern: str - File pattern to match (e.g., "*.pdf")
        - content_match: str (optional) - Text to search within files
        """
        path = params.get("path")
        pattern = params.get("pattern")
        content_match = params.get("content_match")
        
        if not path or not pattern:
            raise ValueError("Both path and pattern parameters are required")
        
        matches = []
        for root, _, files in os.walk(path):
            for file in files:
                if pattern.match(file):
                    file_path = os.path.join(root, file)
                    if content_match:
                        try:
                            async with aiofiles.open(file_path, 'r') as f:
                                content = await f.read()
                                if content_match in content:
                                    matches.append(file_path)
                        except:
                            continue
                    else:
                        matches.append(file_path)
        
        return {
            "matches": matches,
            "total_files": len(matches)
        }
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Directory path to scan"
                },
                "pattern": {
                    "type": "string",
                    "description": "File pattern to match"
                },
                "content_match": {
                    "type": "string",
                    "description": "Optional text to search within files"
                }
            },
            "required": ["path", "pattern"]
        }