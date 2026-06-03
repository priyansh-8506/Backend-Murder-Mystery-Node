from fastapi import APIRouter, HTTPException, status, Depends, Request
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List
from datetime import datetime

from models import (
    Order, OrderCreate, OrderResponse, OrderItem, OrderStatus, PaymentStatus
)
from database import get_database
from auth import get_user_by_id

router = APIRouter(prefix="/orders", tags=["Orders"])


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


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrderCreate,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Create a new order for the current user.
    Requires authentication.
    """
    # Get current user
    user = await get_current_user_from_token(request, db)
    
    # Validate games exist and calculate total
    total_amount = 0.0
    order_items = []
    
    for game_id in order_data.game_ids:
        game = await db.games.find_one({"id": game_id}, {"_id": 0})
        if not game:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Game with id {game_id} not found"
            )
        total_amount += game['price']
    
    # Create order
    order = Order(
        user_id=user.id,
        total_amount=total_amount,
        payment_status=PaymentStatus.PENDING,
        order_status=OrderStatus.PENDING
    )
    
    order_dict = order.model_dump()
    order_dict['created_at'] = order_dict['created_at'].isoformat()
    await db.orders.insert_one(order_dict)
    
    # Create order items
    for game_id in order_data.game_ids:
        game = await db.games.find_one({"id": game_id}, {"_id": 0})
        order_item = OrderItem(
            order_id=order.id,
            game_id=game_id,
            price=game['price']
        )
        order_items.append(order_item)
        await db.order_items.insert_one(order_item.model_dump())
    
    # Return order with items
    response = OrderResponse(**order.model_dump(), items=order_items)
    return response


@router.get("", response_model=List[OrderResponse])
async def get_user_orders(
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Get all orders for the current user.
    Requires authentication.
    """
    # Get current user
    user = await get_current_user_from_token(request, db)
    
    # Fetch orders
    orders_cursor = db.orders.find({"user_id": user.id}, {"_id": 0})
    orders = await orders_cursor.to_list(length=1000)
    
    # Convert timestamps and fetch items for each order
    order_responses = []
    for order in orders:
        if isinstance(order.get('created_at'), str):
            order['created_at'] = datetime.fromisoformat(order['created_at'])
        
        # Fetch order items
        items_cursor = db.order_items.find({"order_id": order['id']}, {"_id": 0})
        items = await items_cursor.to_list(length=100)
        
        order_response = OrderResponse(**order, items=items)
        order_responses.append(order_response)
    
    return order_responses


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: str,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Get details of a specific order.
    Requires authentication. Users can only view their own orders.
    """
    # Get current user
    user = await get_current_user_from_token(request, db)
    
    # Fetch order
    order = await db.orders.find_one({"id": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Check if order belongs to user
    if order['user_id'] != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this order"
        )
    
    # Convert timestamp
    if isinstance(order.get('created_at'), str):
        order['created_at'] = datetime.fromisoformat(order['created_at'])
    
    # Fetch order items
    items_cursor = db.order_items.find({"order_id": order_id}, {"_id": 0})
    items = await items_cursor.to_list(length=100)
    
    order_response = OrderResponse(**order, items=items)
    return order_response
