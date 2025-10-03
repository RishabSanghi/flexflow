# backend/app/routers/credits.py

from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime, timedelta
from ..database import credits_collection, transactions_collection
from ..config.constants import MODEL_CREDIT_COSTS
from ..models import CreditTransaction, UserCredits

router = APIRouter()

@router.get("/credits/status/{user_id}")
async def get_credit_status(user_id: str):
    user_credits = await credits_collection.find_one({"user_id": user_id})
    if not user_credits:
        raise HTTPException(status_code=404, detail="User credits not found")
    
    # Get last 7 days transactions
    seven_days_ago = datetime.now() - timedelta(days=7)
    daily_usage = []
    
    pipeline = [
        {
            "$match": {
                "user_id": user_id,
                "timestamp": {"$gte": seven_days_ago},
                "type": "spent"
            }
        },
        {
            "$group": {
                "_id": {
                    "$dateToString": {"format": "%Y-%m-%d", "date": "$timestamp"}
                },
                "total": {"$sum": "$amount"}
            }
        }
    ]
    
    transactions = await transactions_collection.aggregate(pipeline).to_list(None)
    
    # Format for frontend
    dates = []
    current = seven_days_ago
    while current <= datetime.now():
        dates.append(current.strftime("%Y-%m-%d"))
        current += timedelta(days=1)
    
    usage_by_date = {t["_id"]: t["total"] for t in transactions}
    daily_usage = [
        {
            "day": datetime.strptime(date, "%Y-%m-%d").strftime("%a"),
            "usage": usage_by_date.get(date, 0)
        }
        for date in dates
    ]
    
    return {
        "total_credits": user_credits["total_credits"],
        "used_credits": user_credits["used_credits"],
        "daily_usage": daily_usage
    }

@router.post("/credits/transaction")
async def record_transaction(transaction: CreditTransaction):
    # Insert the transaction record
    await transactions_collection.insert_one(transaction.dict())
    
    # Only update credits for 'spent' type transactions
    if transaction.type == "spent":
        await credits_collection.update_one(
            {"user_id": transaction.user_id},
            {
                "$inc": {
                    "used_credits": transaction.amount
                }
            }
        )
    
    return {"status": "success"}