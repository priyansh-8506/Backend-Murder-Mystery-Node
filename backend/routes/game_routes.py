from fastapi import APIRouter, HTTPException, status, Depends, Request
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Optional
from datetime import datetime

from models import (
    Game, GameCreate, GameUpdate, GameResponse, RoleEnum
)
from database import get_database
from auth import get_user_by_id

router = APIRouter(prefix="/games", tags=["Games"])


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


@router.get("", response_model=List[GameResponse])
async def list_games(
    skip: int = 0,
    limit: int = 100,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    List all available games.
    Public endpoint - no authentication required.
    """
    games_cursor = db.games.find({}, {"_id": 0}).skip(skip).limit(limit)
    games = await games_cursor.to_list(length=limit)
    
    # Convert ISO string timestamps back to datetime objects
    for game in games:
        if isinstance(game.get('created_at'), str):
            game['created_at'] = datetime.fromisoformat(game['created_at'])
    
    return games


@router.get("/{game_id}", response_model=GameResponse)
async def get_game(
    game_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Get details of a specific game.
    Public endpoint - no authentication required.
    """
    game = await db.games.find_one({"id": game_id}, {"_id": 0})
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )
    
    if isinstance(game.get('created_at'), str):
        game['created_at'] = datetime.fromisoformat(game['created_at'])
    
    return game


@router.post("", response_model=GameResponse, status_code=status.HTTP_201_CREATED)
async def create_game(
    game_data: GameCreate,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Create a new game.
    Admin only endpoint.
    """
    # Check if user is admin
    user = await get_current_user_from_token(request, db)
    if user.role != RoleEnum.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Create game
    game = Game(**game_data.model_dump())
    game_dict = game.model_dump()
    game_dict['created_at'] = game_dict['created_at'].isoformat()
    
    await db.games.insert_one(game_dict)
    
    return game


@router.put("/{game_id}", response_model=GameResponse)
async def update_game(
    game_id: str,
    game_data: GameUpdate,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Update a game.
    Admin only endpoint.
    """
    # Check if user is admin
    user = await get_current_user_from_token(request, db)
    if user.role != RoleEnum.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Check if game exists
    existing_game = await db.games.find_one({"id": game_id}, {"_id": 0})
    if not existing_game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )
    
    # Update only provided fields
    update_data = game_data.model_dump(exclude_unset=True)
    if update_data:
        await db.games.update_one(
            {"id": game_id},
            {"$set": update_data}
        )
    
    # Fetch updated game
    updated_game = await db.games.find_one({"id": game_id}, {"_id": 0})
    if isinstance(updated_game.get('created_at'), str):
        updated_game['created_at'] = datetime.fromisoformat(updated_game['created_at'])
    
    return updated_game


@router.delete("/{game_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_game(
    game_id: str,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Delete a game.
    Admin only endpoint.
    """
    # Check if user is admin
    user = await get_current_user_from_token(request, db)
    if user.role != RoleEnum.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Check if game exists
    existing_game = await db.games.find_one({"id": game_id})
    if not existing_game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )
    
    # Delete game
    await db.games.delete_one({"id": game_id})
    
    return None
