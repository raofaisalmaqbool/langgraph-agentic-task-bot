"""LangGraph-based task creation agent."""
import os
import json
from typing import Dict, Any, List
from datetime import datetime

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from .state import TaskState
from database import DatabaseManager
from utils import parse_datetime, format_datetime


class TaskAgent:
    """Agent for managing task creation through conversation."""
    
    def __init__(self, groq_api_key: str, db_path: str = "database/tasks.db"):
        """Initialize the task agent."""
        self.db = DatabaseManager(db_path)
        self.llm = ChatGroq(
            api_key=groq_api_key,
            model_name="mixtral-8x7b-32768",
            temperature=0.3
        )
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state graph."""
        workflow = StateGraph(TaskState)
        
        # Add nodes
        workflow.add_node("parse_input", self._parse_input)
        workflow.add_node("validate_dates", self._validate_dates)
        workflow.add_node("validate_user", self._validate_user)
        workflow.add_node("confirm_task", self._confirm_task)
        workflow.add_node("save_task", self._save_task)
        workflow.add_node("handle_edit", self._handle_edit)
        
        # Set entry point
        workflow.set_entry_point("parse_input")
        
        # Add edges
        workflow.add_conditional_edges(
            "parse_input",
            self._route_after_parse,
            {
                "validate_dates": "validate_dates",
                "handle_edit": "handle_edit",
                "end": END
            }
        )
        
        workflow.add_conditional_edges(
            "validate_dates",
            self._route_after_dates,
            {
                "validate_user": "validate_user",
                "end": END
            }
        )
        
        workflow.add_conditional_edges(
            "validate_user",
            self._route_after_user,
            {
                "confirm_task": "confirm_task",
                "end": END
            }
        )
        
        workflow.add_conditional_edges(
            "confirm_task",
            self._route_after_confirm,
            {
                "save_task": "save_task",
                "parse_input": "parse_input",
                "end": END
            }
        )
        
        workflow.add_edge("save_task", END)
        workflow.add_edge("handle_edit", "parse_input")
        
        # Compile with checkpointer for memory
        memory = MemorySaver()
        return workflow.compile(checkpointer=memory)
    
    def _parse_input(self, state: TaskState) -> TaskState:
        """Parse user input to extract task information."""
        messages = state.get("messages", [])
        if not messages:
            return state
        
        last_message = messages[-1]
        if not isinstance(last_message, HumanMessage):
            return state
        
        user_input = last_message.content
        
        # Check if user wants to edit
        edit_keywords = ["edit", "change", "modify", "update", "correct"]
        if any(keyword in user_input.lower() for keyword in edit_keywords):
            state["edit_requested"] = True
            return state
        
        # Use LLM to extract task information
        system_prompt = """You are a task extraction assistant. Extract task information from user input.

If the user says they want to create/add/make a task/assignment but doesn't provide details, extract what you can infer.

Return a JSON object with these fields (use null for missing fields):
{
    "description": "task description",
    "start_datetime": "natural language date/time for start",
    "end_datetime": "natural language date/time for end",
    "assigned_username": "username to assign task to"
}

Examples:
- "Create report from next Monday to Friday and assign to Alice"
  -> {"description": "Create report", "start_datetime": "next Monday", "end_datetime": "Friday", "assigned_username": "Alice"}
  
- "Schedule meeting tomorrow at 3 PM for 2 hours with Bob"
  -> {"description": "Schedule meeting", "start_datetime": "tomorrow at 3 PM", "end_datetime": "tomorrow at 5 PM", "assigned_username": "Bob"}

- "i want to create new assignment"
  -> {"description": "new assignment", "start_datetime": null, "end_datetime": null, "assigned_username": null}

- "create task called presentation"
  -> {"description": "presentation", "start_datetime": null, "end_datetime": null, "assigned_username": null}

Only return the JSON, nothing else."""
        
        try:
            response = self.llm.invoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_input)
            ])
            
            # Parse the JSON response
            response_text = response.content.strip()
            
            # Extract JSON from markdown code blocks if present
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            extracted = json.loads(response_text)
            
            # Update state with extracted information
            if extracted.get("description"):
                state["description"] = extracted["description"]
                state["description_confirmed"] = True
            
            if extracted.get("start_datetime"):
                state["start_datetime"] = extracted["start_datetime"]
            
            if extracted.get("end_datetime"):
                state["end_datetime"] = extracted["end_datetime"]
            
            if extracted.get("assigned_username"):
                state["assigned_username"] = extracted["assigned_username"]
            
            state["current_step"] = "parsed"
            
            # If no description was extracted, provide a helpful message
            if not state.get("description"):
                response = "I'd like to help you create a task! Please provide a description of what you'd like to do. For example: 'Create a report' or 'Schedule a meeting'."
                state["messages"].append(AIMessage(content=response))
                state["current_step"] = "awaiting_description"
            
        except Exception as e:
            # If parsing fails, ask the user to clarify
            response = "I'd like to help you create a task! Could you please describe what task you'd like to create? For example: 'Create a report from Monday to Friday for Alice'."
            state["messages"].append(AIMessage(content=response))
            state["error_message"] = f"Failed to parse input: {str(e)}"
            state["current_step"] = "parse_error"
        
        return state
    
    def _validate_dates(self, state: TaskState) -> TaskState:
        """Validate and normalize date/time fields."""
        start_raw = state.get("start_datetime")
        end_raw = state.get("end_datetime")
        
        if not start_raw or not end_raw:
            # Ask for missing dates
            missing = []
            if not start_raw:
                missing.append("start date/time")
            if not end_raw:
                missing.append("end date/time")
            
            response = f"I need the following information: {', '.join(missing)}. Please provide them."
            state["messages"].append(AIMessage(content=response))
            state["needs_user_input"] = True
            state["current_step"] = "awaiting_dates"
            return state
        
        # Parse dates
        start_iso = parse_datetime(start_raw)
        end_iso = parse_datetime(end_raw)
        
        if not start_iso or not end_iso:
            failed = []
            if not start_iso:
                failed.append(f"start date '{start_raw}'")
            if not end_iso:
                failed.append(f"end date '{end_raw}'")
            
            response = f"I couldn't parse the following: {', '.join(failed)}. Please provide them in a clearer format."
            state["messages"].append(AIMessage(content=response))
            state["needs_user_input"] = True
            state["current_step"] = "date_parse_error"
            return state
        
        # Validate date logic
        start_dt = datetime.fromisoformat(start_iso)
        end_dt = datetime.fromisoformat(end_iso)
        
        if end_dt <= start_dt:
            response = "The end date/time must be after the start date/time. Please provide valid dates."
            state["messages"].append(AIMessage(content=response))
            state["needs_user_input"] = True
            state["current_step"] = "invalid_date_range"
            return state
        
        # Update state with ISO formatted dates
        state["start_datetime"] = start_iso
        state["end_datetime"] = end_iso
        state["dates_confirmed"] = True
        state["current_step"] = "dates_validated"
        
        return state
    
    def _validate_user(self, state: TaskState) -> TaskState:
        """Validate assigned user exists in database."""
        username = state.get("assigned_username")
        
        if not username:
            # Ask for username
            users = self.db.get_all_users()
            user_list = ", ".join([u["username"] for u in users])
            response = f"Who should this task be assigned to? Available users: {user_list}"
            state["messages"].append(AIMessage(content=response))
            state["needs_user_input"] = True
            state["current_step"] = "awaiting_username"
            return state
        
        # Check if user exists
        user = self.db.get_user_by_username(username)
        
        if not user:
            users = self.db.get_all_users()
            user_list = ", ".join([u["username"] for u in users])
            response = f"User '{username}' not found. Available users: {user_list}. Would you like to use one of these or should I create a new user?"
            state["messages"].append(AIMessage(content=response))
            state["needs_user_input"] = True
            state["current_step"] = "user_not_found"
            return state
        
        state["assigned_user_id"] = user["id"]
        state["user_confirmed"] = True
        state["current_step"] = "user_validated"
        
        return state
    
    def _confirm_task(self, state: TaskState) -> TaskState:
        """Ask user to confirm task details before saving."""
        description = state.get("description", "N/A")
        start_iso = state.get("start_datetime", "")
        end_iso = state.get("end_datetime", "")
        username = state.get("assigned_username", "N/A")
        
        # Format dates for display
        start_formatted = format_datetime(start_iso, "%B %d, %Y at %I:%M %p") if start_iso else "N/A"
        end_formatted = format_datetime(end_iso, "%B %d, %Y at %I:%M %p") if end_iso else "N/A"
        
        confirmation_msg = f"""Please confirm the task details:

**Task Description:** {description}
**Start:** {start_formatted}
**End:** {end_formatted}
**Assigned to:** {username}

Reply with 'yes' to confirm, or tell me what you'd like to change."""
        
        state["messages"].append(AIMessage(content=confirmation_msg))
        state["waiting_for_confirmation"] = True
        state["needs_user_input"] = True
        state["current_step"] = "awaiting_confirmation"
        
        return state
    
    def _save_task(self, state: TaskState) -> TaskState:
        """Save the confirmed task to database."""
        try:
            task_id = self.db.create_task(
                description=state["description"],
                start_datetime=state["start_datetime"],
                end_datetime=state["end_datetime"],
                assigned_user_id=state["assigned_user_id"]
            )
            
            state["task_created"] = True
            state["current_step"] = "completed"
            
            response = f"✅ Task created successfully! (ID: {task_id})"
            state["messages"].append(AIMessage(content=response))
            
        except Exception as e:
            state["error_message"] = f"Failed to save task: {str(e)}"
            state["current_step"] = "save_error"
            response = f"❌ Failed to create task: {str(e)}"
            state["messages"].append(AIMessage(content=response))
        
        return state
    
    def _handle_edit(self, state: TaskState) -> TaskState:
        """Handle edit requests."""
        response = "What would you like to change? You can modify the description, dates, or assigned user."
        state["messages"].append(AIMessage(content=response))
        state["edit_requested"] = False
        state["needs_user_input"] = True
        state["current_step"] = "awaiting_edit"
        return state
    
    # Routing functions
    def _route_after_parse(self, state: TaskState) -> str:
        """Route after parsing input."""
        if state.get("edit_requested"):
            return "handle_edit"
        # If we're awaiting description or had parse error, end here (message already added)
        if state.get("current_step") in ["parse_error", "awaiting_description"]:
            return "end"
        # Route to validate_dates if we have at least a description
        # validate_dates will ask for missing information
        if state.get("description"):
            return "validate_dates"
        return "end"
    
    def _route_after_dates(self, state: TaskState) -> str:
        """Route after validating dates."""
        if state.get("dates_confirmed"):
            return "validate_user"
        return "end"
    
    def _route_after_user(self, state: TaskState) -> str:
        """Route after validating user."""
        if state.get("user_confirmed"):
            return "confirm_task"
        return "end"
    
    def _route_after_confirm(self, state: TaskState) -> str:
        """Route after confirmation."""
        messages = state.get("messages", [])
        if len(messages) > 0:
            last_msg = messages[-1]
            if isinstance(last_msg, HumanMessage):
                content = last_msg.content.lower()
                if any(word in content for word in ["yes", "confirm", "correct", "ok", "sure"]):
                    return "save_task"
                elif any(word in content for word in ["no", "edit", "change", "modify"]):
                    return "parse_input"
        return "end"
    
    def process_message(self, user_message: str, thread_id: str = "default") -> str:
        """
        Process a user message and return the agent's response.
        
        Args:
            user_message: The user's input message
            thread_id: Conversation thread identifier
        
        Returns:
            The agent's response message
        """
        config = {"configurable": {"thread_id": thread_id}}
        
        # Try to get existing state from checkpointer
        try:
            state = self.graph.get_state(config)
            if state.values:
                # Existing conversation - append new message
                current_state = state.values
                current_state["messages"].append(HumanMessage(content=user_message))
            else:
                # New conversation - initialize state
                current_state = {
                    "messages": [HumanMessage(content=user_message)],
                    "description": None,
                    "start_datetime": None,
                    "end_datetime": None,
                    "assigned_username": None,
                    "assigned_user_id": None,
                    "description_confirmed": False,
                    "dates_confirmed": False,
                    "user_confirmed": False,
                    "needs_user_input": False,
                    "waiting_for_confirmation": False,
                    "task_created": False,
                    "edit_requested": False,
                    "current_step": "initial",
                    "error_message": None
                }
        except:
            # Fallback: initialize fresh state
            current_state = {
                "messages": [HumanMessage(content=user_message)],
                "description": None,
                "start_datetime": None,
                "end_datetime": None,
                "assigned_username": None,
                "assigned_user_id": None,
                "description_confirmed": False,
                "dates_confirmed": False,
                "user_confirmed": False,
                "needs_user_input": False,
                "waiting_for_confirmation": False,
                "task_created": False,
                "edit_requested": False,
                "current_step": "initial",
                "error_message": None
            }
        
        # Run the graph
        result = self.graph.invoke(current_state, config)
        
        # Extract the last AI message
        messages = result.get("messages", [])
        for msg in reversed(messages):
            if isinstance(msg, AIMessage):
                return msg.content
        
        # Fallback message if no AI response was generated
        return "I'd love to help you create a task! Please tell me what you'd like to do. For example: 'Create a report from Monday to Friday for Alice' or 'I want to create a new assignment'."
