# 📋 LangGraph Task Management Chatbot

A production-ready Streamlit-based chatbot powered by LangGraph and Groq's open-source API for intelligent task management. The application uses conversational AI to gather, validate, and store tasks in an SQLite database with natural language date parsing and user validation.

## ✨ Features

- **🤖 Conversational Task Creation**: Create tasks through natural conversation
- **📅 Smart Date Parsing**: Understands phrases like "next Monday", "tomorrow at 3 PM", etc.
- **👥 User Validation**: Validates usernames against database with human-in-the-loop confirmation
- **✏️ Mid-Flow Edits**: Change task details during conversation before final submission
- **🔄 Multi-Input Modes**: Provide all details at once or step-by-step
- **💾 SQLite Database**: Lightweight persistent storage with proper schema
- **🎨 Modern UI**: Clean Streamlit interface with sidebar task management

## 🏗️ Project Structure

```
langgraph-agentic-task-bot/
├── app/
│   ├── __init__.py           # App package initialization
│   ├── state.py              # LangGraph state definitions
│   └── task_agent.py         # Main LangGraph workflow implementation
├── database/
│   ├── __init__.py           # Database package initialization
│   └── db_manager.py         # SQLite database operations
├── utils/
│   ├── __init__.py           # Utils package initialization
│   └── date_parser.py        # Natural language date parsing
├── streamlit_app.py          # Main Streamlit application
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
├── .gitignore                # Git ignore rules
└── README.md                 # This file
```

## 🗄️ Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL
);
```

### Tasks Table
```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    description TEXT NOT NULL,
    start_datetime TEXT NOT NULL,
    end_datetime TEXT NOT NULL,
    assigned_user_id INTEGER NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (assigned_user_id) REFERENCES users (id)
);
```

## 🚀 Setup Instructions

### Prerequisites

- Python 3.9 or higher
- Groq API key (get one at [console.groq.com](https://console.groq.com))

### Installation

1. **Clone or navigate to the repository:**
   ```bash
   cd langgraph-agentic-task-bot
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   
   # On Linux/Mac:
   source venv/bin/activate
   
   # On Windows:
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   # Copy the example file
   cp .env.example .env
   
   # Edit .env and add your Groq API key
   nano .env  # or use your preferred editor
   ```
   
   Your `.env` file should look like:
   ```env
   GROQ_API_KEY=gsk_your_actual_api_key_here
   DATABASE_PATH=database/tasks.db
   ```

5. **Run the application:**
   ```bash
   streamlit run streamlit_app.py
   ```

The application will open in your default browser at `http://localhost:8501`

## 📖 Usage Guide

### Creating Tasks

The chatbot supports multiple input styles:

#### All-at-Once Input
Provide all details in a single message:

```
"Create a report task from next Monday to Friday and assign to Alice"
"Schedule meeting tomorrow at 3 PM for 2 hours with Bob"
"Add task: Review documents, starts on Jan 15 at 9 AM, ends Jan 16 at 5 PM, assign to Charlie"
```

#### Step-by-Step Input
Let the bot guide you:

```
User: "I want to create a new task"
Bot: "What is the task description?"
User: "Prepare quarterly report"
Bot: "When should the task start?"
User: "Next Monday at 9 AM"
Bot: "When should the task end?"
User: "Next Friday at 5 PM"
Bot: "Who should this task be assigned to?"
User: "Alice"
Bot: [Shows confirmation with all details]
```

### Natural Language Date Examples

The system understands various date/time formats:

- **Relative dates**: "tomorrow", "next Monday", "in 3 days"
- **Specific dates**: "January 15", "2024-01-15", "15th of March"
- **Times**: "at 3 PM", "9:00 AM", "14:30"
- **Combined**: "tomorrow at 3 PM", "next Monday at 9 AM"
- **Durations**: "for 2 hours", "until 5 PM"

### Editing During Conversation

You can modify task details before final confirmation:

```
User: "Create task: Write report from Monday to Friday, assign to Bob"
Bot: [Shows parsed details]
User: "Actually, change the deadline to next Wednesday"
Bot: [Updates end date]
User: "And assign it to Alice instead"
Bot: [Updates assignee]
User: "Yes, confirm"
Bot: "✅ Task created successfully!"
```

### Managing Users

- View available users in the sidebar
- Add new users via the "Add New User" section
- System comes pre-loaded with sample users: Alice, Bob, Charlie, Diana, Eve

### Viewing Tasks

- All tasks are displayed in the sidebar
- Click on any task to see full details
- Use the "Show Tasks" quick action button

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GROQ_API_KEY` | Your Groq API key (required) | None |
| `DATABASE_PATH` | Path to SQLite database file | `database/tasks.db` |

### LangGraph Workflow

The application uses a state machine with the following nodes:

1. **parse_input**: Extract task information using LLM
2. **validate_dates**: Parse and validate date/time fields
3. **validate_user**: Check if assigned user exists
4. **confirm_task**: Show details and await confirmation
5. **save_task**: Persist to database
6. **handle_edit**: Process edit requests

### Groq Model Configuration

Default model: `mixtral-8x7b-32768`
- Temperature: 0.3 (for consistent extraction)
- Can be modified in `app/task_agent.py`

## 🧪 Testing

### Quick Test Scenarios

1. **Basic task creation:**
   ```
   "Create meeting task tomorrow 2-4 PM assign to Alice"
   ```

2. **Invalid user handling:**
   ```
   "Create task for John" (John doesn't exist)
   → Bot asks for confirmation or correction
   ```

3. **Invalid date handling:**
   ```
   "Task from Friday to Monday" (end before start)
   → Bot asks for valid dates
   ```

4. **Mid-flow editing:**
   ```
   "Task next week for Bob"
   "Change it to Charlie"
   "Update end date to Friday"
   ```

## 🛡️ Error Handling

The application includes comprehensive error handling:

- **Invalid dates**: Prompts for clarification
- **Non-existent users**: Offers to create or select existing users
- **Missing information**: Asks specifically for what's needed
- **API failures**: Graceful error messages with retry suggestions
- **Database errors**: Logged and reported to user

## 📊 Architecture Decisions

### Why LangGraph?

- **State Management**: Built-in conversation state tracking
- **Flow Control**: Conditional routing based on validation results
- **Checkpointing**: Memory across conversation turns
- **Human-in-the-Loop**: Natural confirmation points

### Why Groq?

- **Speed**: Fast inference for real-time chat
- **Open Models**: Access to Mixtral and other OSS models
- **Cost-Effective**: Competitive pricing
- **Simple API**: Easy integration with LangChain

### Why SQLite?

- **Lightweight**: No separate database server needed
- **Portable**: Single file database
- **ACID Compliant**: Reliable transactions
- **Zero Configuration**: Works out of the box

## 🚧 Limitations

- Single-user application (no authentication)
- SQLite suitable for moderate loads (< 100k tasks)
- Requires internet connection for Groq API
- Date parsing accuracy depends on input clarity

## 🔮 Future Enhancements

Potential improvements for production deployment:

- [ ] User authentication and multi-tenancy
- [ ] Task updates and deletion via chat
- [ ] Recurring task support
- [ ] Email notifications
- [ ] Task priority and status tracking
- [ ] Export to calendar formats (iCal, Google Calendar)
- [ ] Analytics dashboard
- [ ] PostgreSQL/MySQL support for scalability

## 🤝 Contributing

This is a demonstration project. For production use, consider:

1. Adding comprehensive unit tests
2. Implementing proper logging (not just print statements)
3. Adding API rate limiting and retry logic
4. Implementing proper security measures
5. Adding monitoring and alerting

## 📝 License

This project is provided as-is for educational and demonstration purposes.

## 🆘 Troubleshooting

### "GROQ_API_KEY not found"
- Ensure `.env` file exists and contains your API key
- Check file is in the project root directory
- Verify no typos in the key name

### "Failed to parse date"
- Try more explicit date formats (e.g., "January 15, 2024 at 3 PM")
- Avoid ambiguous phrases
- Check system timezone settings

### "User not found"
- Verify user exists in sidebar
- Add user via "Add New User" section
- Check for typos in username

### Database locked errors
- Close any other connections to the database
- Restart the application
- Check file permissions on database directory

## 📧 Support

For issues or questions:
1. Check this README thoroughly
2. Review the code comments in each module
3. Test with the example commands provided

---

**Built with ❤️ using LangGraph, Streamlit, and Groq**
