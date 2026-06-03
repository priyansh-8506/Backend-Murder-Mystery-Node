from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
import os
from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
db_name = os.environ.get('DB_NAME', 'murder_mystery_db')

client = AsyncIOMotorClient(mongo_url)
db: AsyncIOMotorDatabase = client[db_name]


async def get_database() -> AsyncIOMotorDatabase:
    """Dependency to get database instance."""
    return db


async def close_database():
    """Close database connection."""
    client.close()
