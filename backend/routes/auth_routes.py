from fastapi import APIRouter, HTTPException, status, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List
from datetime import timedelta

from models import (
    UserCreate, UserLogin, UserResponse, User, UserInDB,
    Token, RoleEnum
)
from auth import (
    get_password_hash, authenticate_user, create_access_token,
    get_user_by_email, get_user_by_id, ACCESS_TOKEN_EXPIRE_MINUTES
)
from database import get_database

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: AsyncIOMotorDatabase = Depends(get_database)):
    """
    Register a new user.
    """
    # Check if user already exists
    existing_user = await get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create user
    hashed_password = get_password_hash(user_data.password)
    user = User(name=user_data.name, email=user_data.email, role=RoleEnum.USER)
    user_in_db = UserInDB(**user.model_dump(), password_hash=hashed_password)
    
    # Save to database
    user_dict = user_in_db.model_dump()
    user_dict['created_at'] = user_dict['created_at'].isoformat()
    await db.users.insert_one(user_dict)
    
    return user


@router.post("/login", response_model=Token)
async def login(credentials: UserLogin, db: AsyncIOMotorDatabase = Depends(get_database)):
    """
    Login user and return JWT token.
    """
    user = await authenticate_user(db, credentials.email, credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.id, "email": user.email, "role": user.role},
        expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer")


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(db: AsyncIOMotorDatabase = Depends(get_database)):
    """
    Get current user information.
    This endpoint requires authentication (JWT token in Authorization header).
    """
    # This will be implemented with authentication middleware
    from fastapi import Request
    
    async def _get_user(request: Request):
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
    
    from fastapi import Request
    from starlette.requests import Request as StarletteRequest
    
    # Get request from context
    import inspect
    frame = inspect.currentframe()
    request = None
    while frame:
        if 'request' in frame.f_locals and isinstance(frame.f_locals['request'], StarletteRequest):
            request = frame.f_locals['request']
            break
        frame = frame.f_back
    
    if request is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    user = await _get_user(request)
    return user
