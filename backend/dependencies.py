from fastapi import Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from database import get_database
from auth import get_current_user, require_admin
from models import User


async def get_db() -> AsyncIOMotorDatabase:
    """Database dependency."""
    return await get_database()


async def get_current_user_dep(db: AsyncIOMotorDatabase = Depends(get_db)) -> User:
    """Get current user dependency with database."""
    from fastapi.security import HTTPBearer
    from fastapi import Request
    
    async def _get_user(request: Request):
        from auth import get_current_user as gcu
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            from fastapi import HTTPException, status
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated"
            )
        
        token = auth_header.split(" ")[1]
        from jose import jwt, JWTError
        from auth import SECRET_KEY, ALGORITHM, get_user_by_id
        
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
    
    return _get_user
