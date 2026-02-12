"""Setup script to initialize the application."""
import os
from pathlib import Path
from database import DatabaseManager


def main():
    """Initialize the application with sample data."""
    print("🚀 Setting up LangGraph Task Management Chatbot...")
    
    # Check for .env file
    if not Path(".env").exists():
        print("⚠️  .env file not found. Creating from template...")
        if Path(".env.example").exists():
            import shutil
            shutil.copy(".env.example", ".env")
            print("✅ .env file created. Please add your GROQ_API_KEY!")
        else:
            print("❌ .env.example not found. Please create .env manually.")
            return
    else:
        print("✅ .env file found")
    
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    # Check for API key
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key or groq_api_key == "your_groq_api_key_here":
        print("⚠️  Please add your GROQ_API_KEY to the .env file")
        print("   Get your key at: https://console.groq.com")
        return
    else:
        print("✅ GROQ_API_KEY configured")
    
    # Initialize database
    db_path = os.getenv("DATABASE_PATH", "database/tasks.db")
    print(f"📦 Initializing database at {db_path}...")
    
    db = DatabaseManager(db_path)
    
    # Add sample users
    print("👥 Adding sample users...")
    db.add_sample_users()
    
    users = db.get_all_users()
    print(f"✅ Database initialized with {len(users)} users:")
    for user in users:
        print(f"   - {user['username']}")
    
    print("\n✨ Setup complete! Run the application with:")
    print("   streamlit run streamlit_app.py")


if __name__ == "__main__":
    main()
