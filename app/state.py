"""State management for the task agent."""
from typing import TypedDict, Optional, List
from typing_extensions import Annotated
from langgraph.graph import add_messages


class TaskState(TypedDict):
    """State for task creation workflow."""
    
    # Conversation messages
    messages: Annotated[List, add_messages]
    
    # Task fields
    description: Optional[str]
    start_datetime: Optional[str]
    end_datetime: Optional[str]
    assigned_username: Optional[str]
    assigned_user_id: Optional[int]
    
    # Validation status
    description_confirmed: bool
    dates_confirmed: bool
    user_confirmed: bool
    
    # Flags
    needs_user_input: bool
    waiting_for_confirmation: bool
    task_created: bool
    edit_requested: bool
    
    # Metadata
    current_step: str
    error_message: Optional[str]
