import asyncio
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Tool
from auth import get_password_hash
from initial_tools import INITIAL_TOOLS
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://lag_admin:secure_password_here@localhost:5432/lag_db")

def init_db():
    engine = create_engine(DATABASE_URL)
    Base.metadata.create_all(bind=engine)
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Create admin user if it doesn't exist
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                username="admin",
                email=os.getenv("ADMIN_EMAIL", "admin@example.com"),
                password_hash=get_password_hash(os.getenv("ADMIN_PASSWORD", "change_this_password")),
                is_admin=True
            )
            db.add(admin)
            db.commit()
            print("Created admin user")
        
        # Initialize tools
        existing_tools = {tool.name: tool for tool in db.query(Tool).all()}
        
        for tool_data in INITIAL_TOOLS:
            if tool_data["name"] not in existing_tools:
                tool = Tool(
                    name=tool_data["name"],
                    description=tool_data["description"],
                    category=tool_data["category"],
                    requires_auth=tool_data["requires_auth"],
                    is_active=True
                )
                db.add(tool)
                print(f"Added tool: {tool_data['name']}")
        
        db.commit()
        print("Database initialization complete")
    
    except Exception as e:
        print(f"Error initializing database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_db()