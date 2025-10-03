# backend/app/routers/auth.py

from fastapi import APIRouter, HTTPException, Depends, status
from pymongo import MongoClient
from passlib.context import CryptContext
from ..models import User, LoginRequest, UserCredits, CreditTransaction,BugReport,EmailRequest,OTPVerificationRequest,PasswordResetRequest
from ..database import credits_collection, transactions_collection, users_collection,bug_reports_collection,otp_collection
import random
import string
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from datetime import datetime, timedelta
import os
from bson import ObjectId
from dotenv import load_dotenv
from pydantic import BaseModel
import jwt as PyJWT
from typing import Optional
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

load_dotenv()

# JWT Configuration
SECRET_KEY = os.getenv("JWT_SECRET_KEY")  # Change in production
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 24

security = HTTPBearer()

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

mail_config = ConnectionConfig(
    MAIL_USERNAME=os.getenv("MAIL_USERNAME"),
    MAIL_PASSWORD=os.getenv("MAIL_PASSWORD"),
    MAIL_FROM="otp@flexflow.in",
    MAIL_PORT=os.getenv("MAIL_PORT"),
    MAIL_SERVER=os.getenv("MAIL_SERVER"),
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=False
)

fastmail = FastMail(mail_config)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    
    to_encode.update({"exp": expire})
    try:
        encoded_jwt = PyJWT.encode(
            to_encode, 
            SECRET_KEY, 
            algorithm=ALGORITHM
        )
        return encoded_jwt
    except Exception as e:
        print(f"Token encoding error: {str(e)}")
        raise

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = PyJWT.decode(
            token, 
            SECRET_KEY, 
            algorithms=[ALGORITHM]
        )
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token"
            )
        user = await users_collection.find_one({"_id": ObjectId(user_id)})
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        return user
    except PyJWT.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except PyJWT.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )


@router.get("/protected-route")
async def protected_route(current_user: dict = Depends(get_current_user)):
    return {"message": "This is protected", "user": current_user}

@router.post("/signup")
async def signup(request: User):
    try:
        # Check if email already exists
        existing_user = await users_collection.find_one({"email": request.email})
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")

        # Hash password
        hashed_password = pwd_context.hash(request.password)

        # Create new user
        new_user = {
            "name": request.name, 
            "email": request.email,
            "password": hashed_password,
            "created_at": datetime.now()
        }
        
        # Insert user and get generated ID
        result = await users_collection.insert_one(new_user)
        user_id = str(result.inserted_id)
        
        # Initialize user credits
        initial_credits = 100  # Default starting credits
        user_credits = {
            "user_id": user_id,
            "total_credits": initial_credits,
            "used_credits": 0
        }
        await credits_collection.insert_one(user_credits)
        
        # Record initial credit transaction
        initial_transaction = {
            "user_id": user_id,
            "amount": initial_credits,
            "model": "signup_bonus",
            "type": "purchased",
            "timestamp": datetime.now()
        }
        await transactions_collection.insert_one(initial_transaction)
        
        # Generate access token
        token = create_access_token({
            "sub": user_id,
            "email": request.email,
            "name": request.name
        })
        
        # Return user data with token
        return {
            "id": user_id,
            "name": request.name,
            "email": request.email,
            "total_credits": initial_credits,
            "used_credits": 0,
            "token": token,
            "token_type": "bearer"
        }
        
    except Exception as e:
        # Clean up if error occurs after user creation
        if 'user_id' in locals():
            await users_collection.delete_one({"_id": ObjectId(user_id)})
            await credits_collection.delete_one({"user_id": user_id})
            await transactions_collection.delete_one({"user_id": user_id})
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/login")
async def login(request: LoginRequest):
    try:
        # Find user by email
        user = await users_collection.find_one({"email": request.email})
        if not user or not pwd_context.verify(request.password, user["password"]):
            raise HTTPException(
                status_code=401, 
                detail="Invalid email or password"
            )
        
        # Get user's credit information
        user_credits = await credits_collection.find_one({"user_id": str(user["_id"])})
        if not user_credits:
            # Initialize credits if not found (fallback for existing users)
            user_credits = {
                "user_id": str(user["_id"]),
                "total_credits": 100,
                "used_credits": 0
            }
            await credits_collection.insert_one(user_credits)
        
        # Generate access token
        token = create_access_token({
            "sub": str(user["_id"]),
            "email": user["email"],
            "name": user["name"]
        })
        
        # Return user profile data with credits and token
        user_data = {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"],
            "total_credits": user_credits["total_credits"],
            "used_credits": user_credits["used_credits"],
            "token": token,
            "token_type": "bearer"
        }
        return user_data
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/user/{user_id}")
async def get_user(user_id: str):
    try:
        user = await users_collection.find_one({"_id": ObjectId(user_id)})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        user_credits = await credits_collection.find_one({"user_id": user_id})
        
        return {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"],
            "total_credits": user_credits["total_credits"],
            "used_credits": user_credits["used_credits"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/user/purchase-credits/{user_id}")
async def purchase_credits(user_id: str, amount: dict):
    try:
        # Update user credits
        result = await credits_collection.update_one(
            {"user_id": user_id},
            {
                "$inc": {
                    "total_credits": amount["amount"]
                }
            }
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="User credits not found")
        
        # Record the transaction
        transaction = {
            "user_id": user_id,
            "amount": amount["amount"],
            "type": "purchased",
            "model": f"buy-{amount['amount']}",
            "timestamp": datetime.now()
        }
        await transactions_collection.insert_one(transaction)
        
        # Get updated credit status
        user_credits = await credits_collection.find_one({"user_id": user_id})
        
        return {
            "status": "success",
            "total_credits": user_credits["total_credits"],
            "message": f"Successfully purchased {amount['amount']} credits"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/user/transactions/{user_id}")
async def get_user_transactions(user_id: str, limit: int = 10):
    try:
        transactions = await transactions_collection.find(
            {"user_id": user_id}
        ).sort("timestamp", -1).limit(limit).to_list(None)
        
        return [
            {
                "id": str(t["_id"]),
                "amount": t["amount"],
                "type": t["type"],
                "model": t["model"],
                "timestamp": t["timestamp"]
            }
            for t in transactions
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.put("/user/update/{user_id}")
async def update_user(user_id: str, update_data: dict):
    try:
        # Verify if email exists for another user
        if "email" in update_data:
            existing_user = await users_collection.find_one({
                "email": update_data["email"],
                "_id": {"$ne": ObjectId(user_id)}
            })
            if existing_user:
                raise HTTPException(status_code=400, detail="Email already in use")
        
        # Hash password if provided
        if "password" in update_data:
            update_data["password"] = pwd_context.hash(update_data["password"])
            
        result = await users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": update_data}
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="User not found")
            
        updated_user = await users_collection.find_one({"_id": ObjectId(user_id)})
        return {
            "id": str(updated_user["_id"]),
            "name": updated_user["name"],
            "email": updated_user["email"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.post("/bug-report")
async def submit_bug_report(report: BugReport):
    try:
        await bug_reports_collection.insert_one(report.dict())
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# First change - send_otp endpoint
@router.post("/send-otp")
async def send_otp(request: EmailRequest):
        
    email = request.email
    existing_otp = await otp_collection.find_one({
        "email": email,
        "created_at": {"$gt": datetime.now() - timedelta(seconds=30)}
    })
    
    if existing_otp:
        raise HTTPException(status_code=429, detail="Please wait 30 seconds before requesting new OTP")
        
    otp = ''.join(random.choices(string.digits, k=6))
    await otp_collection.insert_one({
        "email": email,
        "otp": otp,
        "created_at": datetime.now()
    })
    
    message = MessageSchema(
        subject="FlexFlow - Email Verification",
        recipients=[email],
        body=f"Your verification code is: {otp}",
        subtype="plain"
    )
    await fastmail.send_message(message)
    return {"message": "OTP sent successfully"}

# backend/app/routers/auth.py

@router.post("/verify-otp")
async def verify_otp(request: OTPVerificationRequest):
   # Get latest OTP by timestamp for this email
   verification = await otp_collection.find_one(
       {"email": request.email},
       sort=[("created_at", -1)]  # Sort by creation time descending
   )
   
   if not verification:
       raise HTTPException(status_code=400, detail="No OTP found for this email")

   if verification["otp"] != request.otp:
       await otp_collection.update_one(
           {"_id": verification["_id"]},
           {"$inc": {"attempts": 1}}
       )
       raise HTTPException(status_code=400, detail="Invalid OTP")
   
   if verification.get("verified", False):
       raise HTTPException(status_code=400, detail="OTP already used")
       
   if datetime.now() - verification["created_at"] > timedelta(minutes=30):
       raise HTTPException(status_code=400, detail="OTP expired")

   await otp_collection.update_one(
       {"_id": verification["_id"]},
       {"$set": {"verified": True}}
   )
   return {"message": "Email verified successfully"}

@router.post("/check-email")
async def check_email(request: EmailRequest):
    user = await users_collection.find_one({"email": request.email})
    return {"exists": bool(user)}

# Second change - reset-password endpoint
@router.post("/reset-password")
async def request_reset_password(request: PasswordResetRequest):
    user = await users_collection.find_one({"email": request.email})
    if not user:
        raise HTTPException(status_code=404, detail="Email not found")
        
    # Send OTP
    otp = ''.join(random.choices(string.digits, k=6))
    await otp_collection.insert_one({
        "email": request.email,
        "otp": otp,
        "created_at": datetime.now(),
        "verified": False
    })
    
    message = MessageSchema(
        subject="FlexFlow - Password Reset",
        recipients=[request.email],
        body=f"Your password reset code is: {otp}",
        subtype="plain"
    )
    await fastmail.send_message(message)
    return {"message": "Password reset OTP sent"}

@router.post("/update-password")
async def update_password(request: PasswordResetRequest):
    if not request.otp or not request.new_password:
        raise HTTPException(status_code=400, detail="OTP and new password required")
        
    # Verify OTP
    verification = await otp_collection.find_one(
        {"email": request.email, "verified": False},
        sort=[("created_at", -1)]
    )
    
    if not verification or verification["otp"] != request.otp:
        raise HTTPException(status_code=400, detail="Invalid OTP")
        
    # Update password
    hashed_password = pwd_context.hash(request.new_password)
    await users_collection.update_one(
        {"email": request.email}, 
        {"$set": {"password": hashed_password}}
    )
    
    # Mark OTP as verified
    await otp_collection.update_one(
        {"_id": verification["_id"]},
        {"$set": {"verified": True}}
    )
    
    return {"message": "Password updated successfully"}