# backend/app/routers/image.py

from fastapi import APIRouter, HTTPException
from ..database import credits_collection, transactions_collection
from ..config.constants import MODEL_CREDIT_COSTS
import replicate
import os
from datetime import datetime
import base64
from dotenv import load_dotenv
from ..utils.moderation import check_content_moderation

load_dotenv()

router = APIRouter()
client = replicate.Client(api_token=os.getenv("REPLICATE_API_KEY"))

MODEL_VERSIONS = {
    "sticker-maker": "fofr/sticker-maker:4acb778eb059772225ec213948f0660867b2e03f277448f18cf1800b96a65a1a",
    "sdxl-lightning-4step": "bytedance/sdxl-lightning-4step:5599ed30703defd1d160a25a63321b4dec97101d98b4674bcc56e41f62f35637",
    "flux-schnell": "black-forest-labs/flux-schnell"
}

@router.post("/generate")
async def generate_image(request: dict):
   try:
       user_id = request.get('user_id')
       prompt = request.get('prompt')
       negative_prompt = request.get('negative_prompt', '')
       model = request.get('model')

       user_credits = await credits_collection.find_one({"user_id": user_id})
       if not user_credits:
           raise HTTPException(status_code=404, detail="User credits not found")
       
       credits_to_use = MODEL_CREDIT_COSTS.get(model, 100)
       available_credits = user_credits["total_credits"] - user_credits["used_credits"]
       
       if available_credits < credits_to_use:
           raise HTTPException(status_code=402, detail="Insufficient credits")
       
       await check_content_moderation(request.get('prompt'))

       output = client.run(
           MODEL_VERSIONS.get(model.lower()),
           input={
               "prompt": prompt,
               "negative_prompt": negative_prompt
           }
       )

       # Handle FileOutput object
       image_data = output[0].read()
       base64_image = base64.b64encode(image_data).decode('utf-8')
       image_url = f"data:image/png;base64,{base64_image}"

       await transactions_collection.insert_one({
           "user_id": user_id,
           "amount": credits_to_use,
           "model": model,
           "type": "spent",
           "timestamp": datetime.now()
       })
       
       await credits_collection.update_one(
           {"user_id": user_id},
           {"$inc": {"used_credits": credits_to_use}}
       )
       
       return {
           "image_url": image_url,
           "credits_used": credits_to_use,
           "remaining_credits": available_credits - credits_to_use
       }

   except Exception as e:
       print(f"Error: {str(e)}")  # For debugging
       raise HTTPException(status_code=500, detail=str(e))