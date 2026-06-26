# tool_registry.py
# Self-describing tool system — add tools without changing core code

from typing import Dict, Callable, Any, List
from dataclasses import dataclass
import json

@dataclass
class Tool:
    name: str
    description: str
    parameters: Dict[str, Any]
    handler: Callable
    dangerous: bool = False
    requires_boss: bool = False
    
    def to_schema(self) -> Dict:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters
        }

class ToolRegistry:
    """Self-describing tool system."""
    
    def __init__(self):
        self._tools: Dict[str, Tool] = {}
    
    def register(self, tool: Tool):
        self._tools[tool.name] = tool
    
    def get(self, name: str) -> Tool:
        return self._tools.get(name)
    
    def get_schemas(self) -> List[Dict]:
        return [t.to_schema() for t in self._tools.values()]
    
    def get_all_descriptions(self) -> str:
        lines = []
        for name, tool in self._tools.items():
            params = ", ".join(tool.parameters.get("properties", {}).keys())
            lines.append(f"- {name}({params}): {tool.description}")
            if tool.dangerous:
                lines.append("  [DANGEROUS: Requires confirmation]")
        return "\n".join(lines)
    
    def execute(self, name: str, params: Dict, caller_is_boss: bool = False) -> str:
        tool = self._tools.get(name)
        if not tool:
            return f"Tool '{name}' not found"
        
        if tool.requires_boss and not caller_is_boss:
            return "Only Boss can use this tool"
        
        try:
            return tool.handler(**params)
        except Exception as e:
            return f"Error: {str(e)}"
    
    def list_tools(self) -> List[str]:
        return list(self._tools.keys())