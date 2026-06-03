from fastapi import APIRouter, HTTPException, status, Depends, Request, Header
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Optional
from datetime import datetime
import os
import stripe

from models import (
    PaymentCreate, Payment, PaymentIntentResponse,
    PaymentStatus, OrderStatus, PaymentGateway
)
from database import get_database
from auth import get_user_by_id

router = APIRouter(prefix="/payments", tags=["Payments"])

# Initialize Stripe
stripe.api_key = os.environ.get("STRIPE_SECRET_KEY", "sk_test_dummy_key")


async def get_current_user_from_token(request: Request, db: AsyncIOMotorDatabase):
    """Helper to get current user from JWT token."""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    token = auth_header.split(" ")[1]
    from jose import jwt, JWTError
    from auth import SECRET_KEY, ALGORITHM
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )
    
    user = await get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    return user


@router.post("/create-intent", response_model=PaymentIntentResponse)
async def create_payment_intent(
    payment_data: PaymentCreate,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Create a payment intent for an order.
    Requires authentication.
    """
    # Get current user
    user = await get_current_user_from_token(request, db)
    
    # Fetch order
    order = await db.orders.find_one({"id": payment_data.order_id}, {"_id": 0})
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Check if order belongs to user
    if order['user_id'] != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to pay for this order"
        )
    
    # Check if order is already paid
    if order['payment_status'] == PaymentStatus.PAID:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order is already paid"
        )
    
    # Create payment record
    payment = Payment(
        order_id=payment_data.order_id,
        gateway=payment_data.gateway,
        amount=order['total_amount'],
        status=PaymentStatus.PENDING
    )
    
    await db.payments.insert_one(payment.model_dump())
    
    # Create Stripe payment intent
    try:
        intent = stripe.PaymentIntent.create(
            amount=int(order['total_amount'] * 100),  # Convert to cents
            currency="usd",
            metadata={
                "order_id": payment_data.order_id,
                "payment_id": payment.id,
                "user_id": user.id
            }
        )
        
        # Update payment with transaction_id
        await db.payments.update_one(
            {"id": payment.id},
            {"$set": {"transaction_id": intent.id}}
        )
        
        return PaymentIntentResponse(
            client_secret=intent.client_secret,
            payment_id=payment.id,
            amount=order['total_amount']
        )
    except stripe.error.StripeError as e:
        # Update payment status to failed
        await db.payments.update_one(
            {"id": payment.id},
            {"$set": {"status": PaymentStatus.FAILED}}
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Payment failed: {str(e)}"
        )


@router.post("/confirm/{payment_id}")
async def confirm_payment(
    payment_id: str,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Confirm a payment after successful processing.
    Requires authentication.
    """
    # Get current user
    user = await get_current_user_from_token(request, db)
    
    # Fetch payment
    payment = await db.payments.find_one({"id": payment_id}, {"_id": 0})
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    # Fetch order to verify ownership
    order = await db.orders.find_one({"id": payment['order_id']}, {"_id": 0})
    if not order or order['user_id'] != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized"
        )
    
    # Update payment status
    await db.payments.update_one(
        {"id": payment_id},
        {"$set": {
            "status": PaymentStatus.PAID,
            "paid_at": datetime.utcnow().isoformat()
        }}
    )
    
    # Update order status
    await db.orders.update_one(
        {"id": payment['order_id']},
        {"$set": {
            "payment_status": PaymentStatus.PAID,
            "order_status": OrderStatus.COMPLETED
        }}
    )
    
    return {"message": "Payment confirmed successfully"}


@router.post("/webhook")
async def payment_webhook(
    request: Request,
    stripe_signature: Optional[str] = Header(None),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Handle Stripe webhook events.
    """
    payload = await request.body()
    
    # Verify webhook signature (in production)
    webhook_secret = os.environ.get("STRIPE_WEBHOOK_SECRET")
    
    try:
        if webhook_secret:
            event = stripe.Webhook.construct_event(
                payload, stripe_signature, webhook_secret
            )
        else:
            # For testing without webhook secret
            import json
            event = json.loads(payload)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Webhook error: {str(e)}"
        )
    
    # Handle the event
    if event['type'] == 'payment_intent.succeeded':
        payment_intent = event['data']['object']
        
        # Update payment and order
        payment_id = payment_intent['metadata'].get('payment_id')
        order_id = payment_intent['metadata'].get('order_id')
        
        if payment_id:
            await db.payments.update_one(
                {"id": payment_id},
                {"$set": {
                    "status": PaymentStatus.PAID,
                    "paid_at": datetime.utcnow().isoformat()
                }}
            )
        
        if order_id:
            await db.orders.update_one(
                {"id": order_id},
                {"$set": {
                    "payment_status": PaymentStatus.PAID,
                    "order_status": OrderStatus.COMPLETED
                }}
            )
    
    elif event['type'] == 'payment_intent.payment_failed':
        payment_intent = event['data']['object']
        payment_id = payment_intent['metadata'].get('payment_id')
        
        if payment_id:
            await db.payments.update_one(
                {"id": payment_id},
                {"$set": {"status": PaymentStatus.FAILED}}
            )
    
    return {"status": "success"}
