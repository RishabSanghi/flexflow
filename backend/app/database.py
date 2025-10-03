# backend/app/database.py

from motor.motor_asyncio import AsyncIOMotorClient
from fastapi import Depends
from starlette.requests import Request
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

# Get MongoDB URI from environment variable
MONGO_URI = os.getenv("MONGO_URI")
DATABASE_NAME = os.getenv("DATABASE_NAME")

# Create MongoDB client
client = AsyncIOMotorClient(MONGO_URI)
db = client[DATABASE_NAME]

# Collection references
users_collection = db["users"]
credits_collection = db["usercredits"]
transactions_collection = db["credittransactions"]
chat_collection = db["chathistory"]
deleted_chat_collection = db["chathistory_deleted"]
bug_reports_collection = db["bugreports"]
otp_collection = db["otpverification"]


async def get_database():
    """
    Dependency to get database instance
    """
    return db

async def setup_indexes():
    """
    Setup database indexes for optimized queries
    """
    try:
        # Users collection indexes
        await users_collection.create_index("email", unique=True)
        await users_collection.create_index("created_at")
        
        # Credits collection indexes
        await credits_collection.create_index("user_id", unique=True)
        await credits_collection.create_index([("user_id", 1), ("total_credits", 1)])
        
        # Transactions collection indexes
        await transactions_collection.create_index([("user_id", 1), ("timestamp", -1)])
        await transactions_collection.create_index("timestamp")
        await transactions_collection.create_index([
            ("user_id", 1),
            ("type", 1),
            ("timestamp", -1)
        ])
        
        # Chat collection indexes
        await chat_collection.create_index([("user_id", 1), ("timestamp", -1)])
        await deleted_chat_collection.create_index([("user_id", 1), ("timestamp", -1)])

        # OTP collection indexes
        await otp_collection.create_index("email")
        await otp_collection.create_index("created_at", expireAfterSeconds=600)  # Auto delete after 30 mins
        
        print("Database indexes created successfully")
        
    except Exception as e:
        print(f"Error creating indexes: {str(e)}")
        raise

async def connect_to_mongo():
    """
    Connect to MongoDB and setup indexes
    """
    try:
        # Verify connection
        await client.admin.command('ping')
        print("Connected to MongoDB successfully")
        
        # Setup indexes
        await setup_indexes()
        
    except Exception as e:
        print(f"Could not connect to MongoDB: {str(e)}")
        raise

async def close_mongo_connection():
    """
    Close MongoDB connection
    """
    client.close()
    print("MongoDB connection closed")

# Database dependency
async def get_collection(collection_name: str):
    """
    Get specific collection by name
    """
    return db[collection_name]

# Helper functions for common database operations
async def check_user_exists(user_id: str) -> bool:
    """
    Check if a user exists in the database
    """
    user = await users_collection.find_one({"_id": user_id})
    return user is not None

async def get_user_credits(user_id: str) -> Optional[dict]:
    """
    Get user credits information
    """
    return await credits_collection.find_one({"user_id": user_id})

async def update_user_credits(user_id: str, update_data: dict):
    """
    Update user credits
    """
    return await credits_collection.update_one(
        {"user_id": user_id},
        {"$set": update_data}
    )

# Export collections for use in other modules
__all__ = [
    "db",
    "get_database",
    "users_collection",
    "credits_collection",
    "transactions_collection",
    "chat_collection",
    "connect_to_mongo",
    "close_mongo_connection",
    "get_collection",
    "check_user_exists",
    "get_user_credits",
    "update_user_credits",
    "deleted_chat_collection",
    "bug_reports_collection"
]