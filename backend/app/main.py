from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import chat, auth, credits, image, payment, file
from .database import connect_to_mongo, close_mongo_connection
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI(title="FlexFlow AI Chat API")

# CORS middleware configuration
origins = [
    "*",  # FastAPI server
]  # Replace with your frontend URL in production

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Event handlers for database connection
@app.on_event("startup")
async def startup_db_client():
    await connect_to_mongo()

@app.on_event("shutdown")
async def shutdown_db_client():
    await close_mongo_connection()

# Include routers
app.include_router(chat.router, prefix="/api")
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(chat.router, prefix="/chat", tags=["chat"])
app.include_router(credits.router, prefix="/api", tags=["credits"])
app.include_router(image.router, prefix="/api", tags=["image"])
app.include_router(payment.router, prefix="/api/payment", tags=["payment"])
app.include_router(file.router, prefix="/api", tags=["file"])

# # Include auth routes
# app.include_router(auth.router, prefix="/auth", tags=["auth"])
# # Include other routes (like chat) as needed
# app.include_router(chat.router, prefix="/chat", tags=["chat"])
# # Include other routes (like chat) as needed
# app.include_router(chat.router, prefix="/signup", tags=["signup"])
# # Include other routes (like chat) as needed
# app.include_router(chat.router, prefix="/login", tags=["login"])