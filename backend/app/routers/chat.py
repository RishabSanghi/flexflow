from fastapi import APIRouter, HTTPException
from typing import List, Dict
from ..models import Message, ChatMessage
from ..database import credits_collection, transactions_collection, chat_collection, deleted_chat_collection
from ..config.constants import MODEL_CREDIT_COSTS
from datetime import datetime
import replicate
import os
from bson import ObjectId
from dotenv import load_dotenv
import openai
from openai import OpenAI
from anthropic import Anthropic
from ..utils.moderation import check_content_moderation
import base64
import math
from google import genai
from google.genai import types

load_dotenv()

router = APIRouter()
client = replicate.Client(api_token=os.getenv("REPLICATE_API_KEY"))
openai.api_key = os.getenv("OPENAI_API_KEY")
anthropic = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
deepseek_client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")
gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


MODEL_VERSIONS = {
    "deepseek-v3.2-exp": "deepseek-chat",
    "deepseek-r1": "deepseek-reasoner",
    "gpt-5-mini": "gpt-5-mini-2025-08-07",
    "llama-3-8b-instruct": "meta/meta-llama-3-8b-instruct",
    "gpt-5": "gpt-5-2025-08-07",
    "claude-3.5-haiku": "claude-3-5-haiku-latest",
    "claude-4.5-sonnet": "claude-3-5-sonnet-latest",
    "gemini-2.5-flash": "gemini-2.5-flash",
    "gemini-2.5-pro": "gemini-2.5-pro",
}

def calculate_credits(model, token_count):
    model_costs = MODEL_CREDIT_COSTS.get(model)
    if not model_costs or not isinstance(model_costs, dict):
        return model_costs or 1
        
    base_cost = model_costs["token_cost"]
    remaining_tokens = max(0, token_count - model_costs["base_tokens"])
    increment_cost = math.ceil(remaining_tokens / 500) * model_costs["increment_cost"]
    
    return base_cost + increment_cost

def serialize_doc(doc):
    if doc is None:
        return None
    doc['_id'] = str(doc['_id'])
    if 'timestamp' in doc:
        doc['timestamp'] = doc['timestamp'].isoformat()
    return doc

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")

async def handle_openai_response(model_version, prompt, file_data=None):
    messages = [
        {"role": "system", "content": "You are a helpful assistant. Be concise and clear in your responses."}
    ]
    
    # if file_data and file_data.get("type", "").startswith("jpg"):
    #     image_path = file_data.get("content")
    #     base64_image = encode_image(image_path)
    #     messages.append({
    #         "role": "user", 
    #         "content": [
    #             {"type": "text", "text": prompt},
    #             {"type": "image_url", "image_url": {
    #                 "url": f"data:image/jpeg;base64,{base64_image}"
    #             }}
    #         ]
    #     })
    messages.append({"role": "user", "content": prompt})

    response = openai.chat.completions.create(
        model=model_version,
        messages=messages,
        temperature=1
    )

    return response.choices[0].message.content

async def handle_deepseek_response(model_version,prompt):

    response = deepseek_client.chat.completions.create(
        model=model_version,
        messages=[
            {"role": "system", "content": "You are a helpful assistant"},
            {"role": "user", "content": prompt},
        ],
        stream=False
    )

    return response.choices[0].message.content

async def handle_claude_response(model_version,prompt):
    response = anthropic.messages.create(
        model=model_version,
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.content[0].text

async def handle_replicate_response(model_version, prompt):
    output = client.run(
        model_version,
        input={
            "prompt": prompt,
            "temperature": 0.7,
            "top_p": 0.9,
            "max_new_tokens": 500,
            "repetition_penalty": 1.1
        }
    )
    return ''.join(output)

async def handle_gemini_response(model_version,prompt):

    response = gemini_client.models.generate_content(
    model=model_version,
    contents=prompt,)

    return response.text

@router.post("/chat")
async def create_chat_message(message: Message):
    try:
        user_credits = await credits_collection.find_one({"user_id": message.user_id})
        if not user_credits:
            raise HTTPException(status_code=404, detail="User credits not found")
        
        credits_to_use = calculate_credits(message.model, message.token_count)
        available_credits = user_credits["total_credits"] - user_credits["used_credits"]
        
        if available_credits < credits_to_use:
            raise HTTPException(status_code=402, detail="Insufficient credits")
        
        await check_content_moderation(message.content)

        session_id = message.session_id or datetime.now().strftime("%Y%m%d%H%M%S")
        existing_chat = await chat_collection.find_one({"session_id": session_id})
        existing_title = existing_chat.get('title') if existing_chat else None

        # Construct prompt with file content if present
        formatted_prompt = ""
        if message.context:
            for ctx in message.context[-5:]:
                formatted_prompt += f"Human: {ctx['content']}\nAssistant: {ctx['response']}\n\n"

        if message.file_content:
            file_type = message.file_content.get("type")
            content = message.file_content.get("content")
            formatted_prompt = f"File content ({file_type}):\n{content}\n" + formatted_prompt
            formatted_prompt += f"\nHuman: {message.content}\n"
        else:
            formatted_prompt += f"Human: {message.content}\n"
        
        # Route to appropriate API based on model
        if message.model.lower() in ("gpt-5","gpt-5-mini"):
            response_text = await handle_openai_response(MODEL_VERSIONS[message.model.lower()], formatted_prompt, file_data=message.file_content)
        elif message.model.lower() in ("deepseek-v3.2-exp","deepseek-r1"):
            response_text = await handle_deepseek_response(MODEL_VERSIONS[message.model.lower()], formatted_prompt)
        elif message.model.lower() in ("claude-3.5-haiku","claude-4.5-sonnet"):
            response_text = await handle_claude_response(MODEL_VERSIONS[message.model.lower()], formatted_prompt)
        elif message.model.lower() in ("gemini-2.5-flash","gemini-2.5-pro"):
            response_text = await handle_gemini_response(MODEL_VERSIONS[message.model.lower()], formatted_prompt)
        else:
            response_text = await handle_replicate_response(MODEL_VERSIONS[message.model.lower()], formatted_prompt)

        chat_message = {
            "user_id": message.user_id,
            "content": message.content,
            "response": response_text,
            "model": message.model,
            "timestamp": datetime.now(),
            "session_id": session_id,
            "file_content": message.file_content,
            "title": existing_title or message.title 
        }
        
        await chat_collection.insert_one(chat_message)

        await transactions_collection.insert_one({
            "user_id": message.user_id,
            "amount": credits_to_use,
            "model": message.model,
            "type": "spent",
            "timestamp": datetime.now()
        })
        await credits_collection.update_one(
            {"user_id": message.user_id},
            {"$inc": {"used_credits": credits_to_use}}
        )
        
        return {
            "content": response_text,
            "credits_used": credits_to_use,
            "remaining_credits": available_credits - credits_to_use,
            "session_id": session_id
        }

    except Exception as e:
        print(f"Error processing message: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/chat/messages/{session_id}")
async def get_chat_messages(session_id: str, user_id: str):
    try:
        messages = await chat_collection.find({
            "session_id": session_id,
            "user_id": user_id
        }).sort("timestamp", 1).to_list(None)
        
        # Serialize each message
        return [serialize_doc(msg) for msg in messages]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/chat/history/{user_id}")
async def get_chat_history(user_id: str):
    try:
        pipeline = [
            {"$match": {"user_id": user_id}},
            {"$sort": {"timestamp": -1}},
            {
                "$group": {
                    "_id": "$session_id",
                    "messages": {"$first": {
                        "_id": {"$toString": "$_id"},
                        "content": "$content", 
                        "model": "$model",
                        "timestamp": "$timestamp",
                        "session_id": "$session_id",
                        "title": "$title"
                    }},
                    "lastMessage": {
                        "$first": {
                            "$cond": {
                                "if": "$title",
                                "then": "$title",
                                "else": "$content"
                            }
                        }
                    },
                    "title": {"$first": "$title"},
                    "model": {"$first": "$model"},
                    "timestamp": {"$first": "$timestamp"}
                }
            },
            {"$sort": {"timestamp": -1}}
        ]
        
        chats = await chat_collection.aggregate(pipeline).to_list(None)
        
        for chat in chats:
            if 'timestamp' in chat:
                chat['timestamp'] = chat['timestamp'].isoformat()
                
        return chats
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/chat/title/{session_id}")
async def update_chat_title(session_id: str, user_id: str, title: str):
    try:
        result = await chat_collection.update_many(
            {"session_id": session_id, "user_id": user_id},
            {"$set": {"title": title}}
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Chat not found")
            
        return {"status": "success", "modified_count": result.modified_count}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

@router.delete("/chat/{session_id}")
async def delete_chat_session(session_id: str, user_id: str):
    try:
        # Get all messages from session
        messages = await chat_collection.find({
            "session_id": session_id,
            "user_id": user_id
        }).to_list(None)
        
        if not messages:
            raise HTTPException(status_code=404, detail="Chat session not found")
        
        # Move messages to deleted collection
        if messages:
            await deleted_chat_collection.insert_many(messages)
        
        # Delete from original collection
        result = await chat_collection.delete_many({
            "session_id": session_id,
            "user_id": user_id
        })
            
        return {
            "status": "success",
            "deleted_count": result.deleted_count
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/chat/search/{user_id}")
async def search_chats(user_id: str, query: str):
    try:
        messages = await chat_collection.find({
            "user_id": user_id,
            "$or": [
                {"content": {"$regex": query, "$options": "i"}},
                {"response": {"$regex": query, "$options": "i"}}
            ]
        }).sort("timestamp", -1).to_list(None)
        
        return messages
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.put("/chat/name/{session_id}")
async def update_chat_name(session_id: str, user_id: str, name: str):
    try:
        result = await chat_collection.update_many(
            {"session_id": session_id, "user_id": user_id},
            {
                "$set": {
                    "content": name
                }
            }
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Chat not found")
            
        return {"status": "success", "modified_count": result.modified_count}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))