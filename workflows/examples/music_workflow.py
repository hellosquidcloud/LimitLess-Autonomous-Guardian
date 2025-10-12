from typing import List, Dict, Any
from dataclasses import dataclass

@dataclass
class WorkflowStep:
    tool_name: str
    params: Dict[str, Any]
    condition: str = ""  # Conditional logic for step execution
    retry_config: Dict[str, Any] = None

@dataclass
class Workflow:
    name: str
    description: str
    triggers: List[str]  # Natural language patterns that trigger this workflow
    steps: List[WorkflowStep]
    context_requirements: List[str]  # Required context for workflow execution

# Example workflow definition
MUSIC_DOWNLOAD_WORKFLOW = Workflow(
    name="download_and_save_music",
    description="Download music from the internet and save it to the specified location",
    triggers=[
        "download this song",
        "get this music",
        "save this song",
    ],
    steps=[
        WorkflowStep(
            tool_name="web_search",
            params={"query": "{user_query}", "type": "music"}
        ),
        WorkflowStep(
            tool_name="file_extractor",
            params={"url": "{web_search.result_url}"}
        ),
        WorkflowStep(
            tool_name="file_saver",
            params={
                "content": "{file_extractor.content}",
                "path": "{user_preferences.music_folder}/{file_extractor.filename}"
            }
        )
    ],
    context_requirements=[
        "user_query",
        "user_preferences.music_folder"
    ]
)