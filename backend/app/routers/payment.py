from fastapi import APIRouter, HTTPException
import razorpay
import os
from dotenv import load_dotenv

load_dotenv()
router = APIRouter()

razorpay_client = razorpay.Client(
    auth=(os.getenv('RAZORPAY_KEY_ID'), os.getenv('RAZORPAY_SECRET_KEY'))
)

@router.post("/create-order")
async def create_order(amount: dict):
    try:
        data = {
            'amount': amount['amount'] * 118,  # Amount in paise
            'currency': 'INR',
            'notes': {
                'credits': str(amount['credits'])
            }
        }
        order = razorpay_client.order.create(data=data)
        return order
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/verify-payment")
async def verify_payment(payment_details: dict):
    try:
        params_dict = {
            'razorpay_payment_id': payment_details['razorpay_payment_id'],
            'razorpay_order_id': payment_details['razorpay_order_id'],
            'razorpay_signature': payment_details['razorpay_signature']
        }
        razorpay_client.utility.verify_payment_signature(params_dict)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid payment signature")