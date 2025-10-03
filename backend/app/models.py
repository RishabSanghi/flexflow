from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict
from datetime import datetime

class Message(BaseModel):
    content: str
    model: str
    user_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    context: Optional[List[Dict[str, str]]] = None
    session_id: Optional[str] = None
    file_content: Optional[Dict] = None
    title: Optional[str] = None  # Add this field
    token_count: int

class ChatMessage(BaseModel):
    user_id: str
    content: str
    response: str
    model: str
    timestamp: datetime = Field(default_factory=datetime.now)
    session_id: str

class ChatSession(BaseModel):
    id: str
    user_id: str
    model: str
    last_message: str
    timestamp: datetime
    message_count: int

class CreditUsage(BaseModel):
    date: datetime
    credits_used: int
    model: str

class UserProfile(BaseModel):
    username: str
    user_id: str
    total_credits: int = 100
    used_credits: int = 0
    chat_history: List[str] = []

class User(BaseModel):
    name: str
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class CreditTransaction(BaseModel):
    user_id: str
    amount: int
    model: str
    timestamp: datetime = Field(default_factory=datetime.now)
    type: str  # 'spent' or 'purchased'

class UserCredits(BaseModel):
    user_id: str
    total_credits: int = 100
    used_credits: int = 0

class MessageContext(BaseModel):
    role: str  # 'user' or 'assistant'
    content: str
    
    def format_for_prompt(self) -> str:
        prefix = "Human: " if self.role == "user" else "Assistant: "
        return f"{prefix}{self.content}"

class SearchQuery(BaseModel):
    query: str
    user_id: str

class ChatSearchResult(BaseModel):
    session_id: str
    content: str
    response: str
    model: str
    timestamp: datetime
    snippet: str

class ImageGenerationRequest(BaseModel):
    prompt: str
    negative_prompt: str = ""  # Default empty string
    user_id: str

    class Config:
        from_attributes = True  # For Pydantic v2 compatibility

class BugReport(BaseModel):
    user_id: str
    username: str
    type: str  
    page_name: str
    description: str
    timestamp: datetime = Field(default_factory=datetime.now)

class EmailRequest(BaseModel):
    email: EmailStr

class PasswordResetRequest(BaseModel):
    email: EmailStr
    new_password: str | None = None
    otp: str | None = None

class OTPVerificationRequest(BaseModel):
    email: EmailStr
    otp: str

