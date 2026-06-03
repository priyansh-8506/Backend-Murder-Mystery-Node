from fastapi import APIRouter, HTTPException, status, Depends, Request, UploadFile, File
from fastapi.responses import FileResponse
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Optional
from datetime import datetime
import os
import shutil
from pathlib import Path

from models import (
    PDFFile, PDFFileCreate, PDFAccessLog, PaymentStatus, RoleEnum
)
from database import get_database
from auth import get_user_by_id

router = APIRouter(prefix="/pdf", tags=["PDF Access"])

# PDF storage directory
PDF_STORAGE_DIR = Path("/app/backend/pdf_storage")
PDF_STORAGE_DIR.mkdir(exist_ok=True)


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


async def check_pdf_access(user_id: str, game_id: str, db: AsyncIOMotorDatabase) -> bool:
    """
    Check if user has access to a game's PDF.
    User must have a completed order with paid status for this game.
    """
    # Find user's orders
    orders_cursor = db.orders.find({
        "user_id": user_id,
        "payment_status": PaymentStatus.PAID
    }, {"_id": 0})
    orders = await orders_cursor.to_list(length=1000)
    
    # Check if any order contains this game
    for order in orders:
        order_items = await db.order_items.find({
            "order_id": order['id'],
            "game_id": game_id
        }, {"_id": 0}).to_list(length=100)
        
        if order_items:
            return True
    
    return False


@router.get("/access/{game_id}")
async def check_access(
    game_id: str,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Check if the current user has access to download a game's PDF.
    Requires authentication.
    """
    # Get current user
    user = await get_current_user_from_token(request, db)
    
    # Check if game exists
    game = await db.games.find_one({"id": game_id}, {"_id": 0})
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )
    
    # Check if user has access
    has_access = await check_pdf_access(user.id, game_id, db)
    
    return {
        "has_access": has_access,
        "game_id": game_id,
        "game_title": game['title']
    }


@router.get("/download/{game_id}")
async def download_pdf(
    game_id: str,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Download a game's PDF.
    Requires authentication and valid purchase.
    """
    # Get current user
    user = await get_current_user_from_token(request, db)
    
    # Check if game exists
    game = await db.games.find_one({"id": game_id}, {"_id": 0})
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found"
        )
    
    # Check if user has access
    has_access = await check_pdf_access(user.id, game_id, db)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must purchase this game before downloading the PDF"
        )
    
    # Get PDF file info
    if not game.get('pdf_file_key'):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PDF file not available for this game"
        )
    
    pdf_file = await db.pdf_files.find_one({"file_key": game['pdf_file_key']}, {"_id": 0})
    if not pdf_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PDF file not found"
        )
    
    # Log access
    access_log = PDFAccessLog(
        order_id="",  # Could fetch the specific order
        game_id=game_id,
        user_id=user.id,
        ip_address=request.client.host if request.client else None
    )
    log_dict = access_log.model_dump()
    log_dict['accessed_at'] = log_dict['accessed_at'].isoformat()
    await db.pdf_access_logs.insert_one(log_dict)
    
    # Return file
    file_path = PDF_STORAGE_DIR / pdf_file['file_key']
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PDF file not found on server"
        )
    
    return FileResponse(
        path=str(file_path),
        filename=pdf_file['file_name'],
        media_type="application/pdf"
    )


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_pdf(
    file: UploadFile = File(...),
    game_id: Optional[str] = None,
    request: Request = None,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Upload a PDF file for a game.
    Admin only endpoint.
    """
    # Check if user is admin
    user = await get_current_user_from_token(request, db)
    if user.role != RoleEnum.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are allowed"
        )
    
    # Generate unique file key
    import uuid
    file_key = f"{uuid.uuid4()}_{file.filename}"
    file_path = PDF_STORAGE_DIR / file_key
    
    # Save file
    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}"
        )
    
    # Create PDF file record
    pdf_file = PDFFile(
        file_name=file.filename,
        file_key=file_key,
        file_url=None
    )
    
    pdf_dict = pdf_file.model_dump()
    pdf_dict['created_at'] = pdf_dict['created_at'].isoformat()
    await db.pdf_files.insert_one(pdf_dict)
    
    # If game_id provided, link PDF to game
    if game_id:
        game = await db.games.find_one({"id": game_id})
        if game:
            await db.games.update_one(
                {"id": game_id},
                {"$set": {"pdf_file_key": file_key}}
            )
    
    return {
        "message": "PDF uploaded successfully",
        "file_key": file_key,
        "file_name": file.filename,
        "pdf_id": pdf_file.id
    }
