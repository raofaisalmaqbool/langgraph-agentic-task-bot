# 🚀 Quick Start Guide

Get up and running with the Task Management Chatbot in 5 minutes!

## Prerequisites

- Python 3.9+
- A Groq API key ([Get one free here](https://console.groq.com))

## Setup Steps

### 1. Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate     # Windows

# Install packages
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your Groq API key
nano .env
```

Your `.env` should contain:
```env
GROQ_API_KEY=gsk_your_actual_groq_api_key_here
DATABASE_PATH=database/tasks.db
```

### 3. Initialize the Database

```bash
python setup.py
```

This will:
- Create the SQLite database
- Add sample users (Alice, Bob, Charlie, Diana, Eve)
- Verify your configuration

### 4. Test Your Setup (Optional)

```bash
python test_setup.py
```

This validates that everything is installed correctly.

### 5. Run the Application

```bash
streamlit run streamlit_app.py
```

The app will open in your browser at `http://localhost:8501`

## 🎯 Try These Commands

Once the app is running, try these in the chat:

### Example 1: All-at-Once
```
Create a report task from next Monday to Friday and assign to Alice
```

### Example 2: Step-by-Step
```
I want to create a new task
```
Then answer the questions as prompted.

### Example 3: With Specific Times
```
Schedule meeting tomorrow at 3 PM for 2 hours with Bob
```

### Example 4: Edit Before Saving
```
Create task: Write documentation from Monday to Wednesday for Charlie
Actually, change it to Friday
And assign to Diana instead
Yes, confirm
```

## 🎨 UI Features

- **Sidebar**: View all tasks and manage users
- **Chat**: Natural conversation with the bot
- **Quick Actions**: One-click commands for common tasks
- **Examples**: Built-in examples to guide you

## ❓ Common Issues

### "GROQ_API_KEY not found"
→ Make sure `.env` file exists and contains your API key

### "Module not found" errors
→ Run `pip install -r requirements.txt` again

### Date parsing issues
→ Use clearer formats like "January 15, 2024 at 3 PM"

## 📚 Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check the [architecture decisions](README.md#-architecture-decisions)
- Explore the code in `app/task_agent.py` to understand the workflow

## 💡 Tips

1. **Natural Language**: Don't overthink it—just describe your task naturally
2. **Edit Anytime**: You can change any detail before confirming
3. **Add Users**: Create new users on the fly in the sidebar
4. **View Tasks**: All tasks are shown in the sidebar with full details

---

**Need help?** Check the [Troubleshooting](README.md#-troubleshooting) section in the README.
