"""Streamlit-based chatbot interface for task management."""
import os
import streamlit as st
from dotenv import load_dotenv
from datetime import datetime

from app import TaskAgent
from database import DatabaseManager
from utils import format_datetime

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Task Management Chatbot",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .stChatMessage {
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .task-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "👋 Hello! I'm your task management assistant. I can help you create tasks with natural language.\n\n**Examples:**\n- \"Create a report task from next Monday to Friday and assign to Alice\"\n- \"Schedule meeting tomorrow at 3 PM for 2 hours with Bob\"\n- \"I want to create a new task\" (I'll guide you step by step)\n\nWhat task would you like to create?"
        }
    ]

if "agent" not in st.session_state:
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key:
        st.error("⚠️ GROQ_API_KEY not found in environment variables. Please set it in your .env file.")
        st.stop()
    
    db_path = os.getenv("DATABASE_PATH", "database/tasks.db")
    st.session_state.agent = TaskAgent(groq_api_key, db_path)
    st.session_state.db = DatabaseManager(db_path)
    
    # Add sample users if database is empty
    if not st.session_state.db.get_all_users():
        st.session_state.db.add_sample_users()

if "thread_id" not in st.session_state:
    st.session_state.thread_id = f"thread_{datetime.now().strftime('%Y%m%d_%H%M%S')}"


def display_task_list():
    """Display all tasks in the sidebar."""
    st.sidebar.header("📋 All Tasks")
    
    tasks = st.session_state.db.get_all_tasks()
    
    if not tasks:
        st.sidebar.info("No tasks yet. Create one by chatting with the bot!")
        return
    
    for task in tasks:
        with st.sidebar.expander(f"Task #{task['id']}: {task['description'][:30]}..."):
            st.write(f"**Description:** {task['description']}")
            st.write(f"**Start:** {format_datetime(task['start_datetime'])}")
            st.write(f"**End:** {format_datetime(task['end_datetime'])}")
            st.write(f"**Assigned to:** {task['username']}")
            st.write(f"**Created:** {format_datetime(task['created_at'])}")


def display_users():
    """Display all users in the sidebar."""
    st.sidebar.header("👥 Users")
    
    users = st.session_state.db.get_all_users()
    
    if users:
        user_names = ", ".join([u["username"] for u in users])
        st.sidebar.info(f"Available users: **{user_names}**")
    else:
        st.sidebar.warning("No users found.")
    
    # Add user functionality
    with st.sidebar.expander("➕ Add New User"):
        new_username = st.text_input("Username", key="new_user")
        if st.button("Add User"):
            if new_username:
                user_id = st.session_state.db.add_user(new_username)
                if user_id:
                    st.success(f"✅ User '{new_username}' added!")
                    st.rerun()
                else:
                    st.error(f"❌ User '{new_username}' already exists!")
            else:
                st.warning("Please enter a username.")


def main():
    """Main application function."""
    
    # Header
    st.markdown('<div class="main-header">📋 Task Management Chatbot</div>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.title("⚙️ Control Panel")
        
        # Display users
        display_users()
        
        st.markdown("---")
        
        # Display tasks
        display_task_list()
        
        st.markdown("---")
        
        # Clear chat button
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = [
                {
                    "role": "assistant",
                    "content": "👋 Hello! I'm your task management assistant. I can help you create tasks with natural language.\n\n**Examples:**\n- \"Create a report task from next Monday to Friday and assign to Alice\"\n- \"Schedule meeting tomorrow at 3 PM for 2 hours with Bob\"\n- \"I want to create a new task\" (I'll guide you step by step)\n\nWhat task would you like to create?"
                }
            ]
            st.session_state.thread_id = f"thread_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            st.rerun()
    
    # Main chat interface
    col1, col2, col3 = st.columns([1, 3, 1])
    
    with col2:
        st.markdown("### 💬 Chat with the Task Bot")
        st.markdown("Tell me about the task you want to create. You can provide all details at once or step by step.")
        
        # Display chat messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        # Chat input - always at the bottom
        if prompt := st.chat_input("Type your message here..."):
            # Add user message to chat
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            # Get agent response
            try:
                response = st.session_state.agent.process_message(
                    prompt,
                    st.session_state.thread_id
                )
                st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as e:
                error_msg = f"❌ Error: {str(e)}"
                st.session_state.messages.append({"role": "assistant", "content": error_msg})
            
            # Rerun to display new messages
            st.rerun()
        
        # Quick action buttons
        st.markdown("---")
        st.markdown("**Quick Actions:**")
        
        col_a, col_b, col_c = st.columns(3)
        
        with col_a:
            if st.button("📝 Create Task", use_container_width=True):
                prompt = "I want to create a new task"
                st.session_state.messages.append({"role": "user", "content": prompt})
                response = st.session_state.agent.process_message(prompt, st.session_state.thread_id)
                st.session_state.messages.append({"role": "assistant", "content": response})
                st.rerun()
        
        with col_b:
            if st.button("👥 Show Users", use_container_width=True):
                users = st.session_state.db.get_all_users()
                user_list = ", ".join([u["username"] for u in users])
                msg = f"Available users: {user_list}"
                st.session_state.messages.append({"role": "assistant", "content": msg})
                st.rerun()
        
        with col_c:
            if st.button("📋 Show Tasks", use_container_width=True):
                tasks = st.session_state.db.get_all_tasks()
                if tasks:
                    msg = f"You have {len(tasks)} task(s). Check the sidebar for details."
                else:
                    msg = "No tasks yet. Create one by describing what you need!"
                st.session_state.messages.append({"role": "assistant", "content": msg})
                st.rerun()
        
        # Examples
        with st.expander("💡 Example Commands"):
            st.markdown("""
            Try these example commands:
            
            **All-at-once:**
            - "Create a report task from next Monday to Friday and assign to Alice"
            - "Schedule meeting tomorrow at 3 PM for 2 hours with Bob"
            - "Add task: Review documents, starts on Jan 15 at 9 AM, ends Jan 16 at 5 PM, assign to Charlie"
            
            **Step-by-step:**
            - "I want to create a new task"
            - Then provide details as asked
            
            **Edit during conversation:**
            - "Actually, change the date to next Tuesday"
            - "Make it assigned to Diana instead"
            - "Update the description to include client feedback"
            """)


if __name__ == "__main__":
    main()
