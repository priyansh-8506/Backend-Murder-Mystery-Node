import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from database import db, close_database
from auth import get_password_hash
from models import RoleEnum, User, UserInDB, Game
import uuid


async def seed_database():
    """
    Seed the database with initial data:
    - Admin user
    - Sample games
    """
    print("Starting database seeding...")
    
    # Clear existing data (optional - comment out in production)
    print("Clearing existing data...")
    await db.users.delete_many({})
    await db.games.delete_many({})
    await db.orders.delete_many({})
    await db.order_items.delete_many({})
    await db.payments.delete_many({})
    await db.pdf_files.delete_many({})
    await db.pdf_access_logs.delete_many({})
    
    # Create admin user
    print("Creating admin user...")
    admin_password = "admin123"
    admin_user = User(
        name="Admin User",
        email="admin@murdermystery.com",
        role=RoleEnum.ADMIN
    )
    admin_user_in_db = UserInDB(
        **admin_user.model_dump(),
        password_hash=get_password_hash(admin_password)
    )
    
    admin_dict = admin_user_in_db.model_dump()
    admin_dict['created_at'] = admin_dict['created_at'].isoformat()
    await db.users.insert_one(admin_dict)
    print(f"✓ Admin user created: {admin_user.email} / {admin_password}")
    
    # Create regular test user
    print("Creating test user...")
    test_password = "user123"
    test_user = User(
        name="Test User",
        email="user@test.com",
        role=RoleEnum.USER
    )
    test_user_in_db = UserInDB(
        **test_user.model_dump(),
        password_hash=get_password_hash(test_password)
    )
    
    test_dict = test_user_in_db.model_dump()
    test_dict['created_at'] = test_dict['created_at'].isoformat()
    await db.users.insert_one(test_dict)
    print(f"✓ Test user created: {test_user.email} / {test_password}")
    
    # Create sample games
    print("Creating sample games...")
    games = [
        {
            "title": "Murder at the Mansion",
            "description": "A thrilling murder mystery set in a Victorian mansion. Someone has killed Lord Blackwood during his birthday party. Can you find the killer among the guests?",
            "price": 29.99,
            "cover_image": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?w=500"
        },
        {
            "title": "Death on the Orient Express",
            "description": "A classic murder mystery on a luxury train. A wealthy passenger is found dead. Everyone is a suspect!",
            "price": 34.99,
            "cover_image": "https://images.unsplash.com/photo-1474487548417-781cb71495f3?w=500"
        },
        {
            "title": "The Poisoned Chalice",
            "description": "Medieval mystery at a royal feast. The king's advisor has been poisoned. Solve the mystery before the kingdom falls into chaos.",
            "price": 24.99,
            "cover_image": "https://images.unsplash.com/photo-1532012197267-da84d127e765?w=500"
        },
        {
            "title": "Casino Royale Mystery",
            "description": "High-stakes murder at an exclusive casino. A professional gambler is found dead. Was it revenge or something more sinister?",
            "price": 39.99,
            "cover_image": "https://images.unsplash.com/photo-1596838132731-3301c3fd4317?w=500"
        },
        {
            "title": "The Haunted Hotel",
            "description": "A spine-chilling mystery at an old hotel. Guests are disappearing one by one. Uncover the truth before you're next!",
            "price": 27.99,
            "cover_image": "https://images.unsplash.com/photo-1566073771259-6a8506099945?w=500"
        }
    ]
    
    for game_data in games:
        game = Game(**game_data)
        game_dict = game.model_dump()
        game_dict['created_at'] = game_dict['created_at'].isoformat()
        await db.games.insert_one(game_dict)
        print(f"✓ Game created: {game.title} - ${game.price}")
    
    print("\n" + "=" * 60)
    print("Database seeding completed successfully!")
    print("=" * 60)
    print("\nTest Credentials:")
    print(f"Admin: admin@murdermystery.com / admin123")
    print(f"User: user@test.com / user123")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(seed_database())
    asyncio.run(close_database())
