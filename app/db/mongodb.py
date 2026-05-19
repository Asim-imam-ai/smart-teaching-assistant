from typing import Optional

from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database

from core.config import settings


class MongoDB:
    """
    Manager for MongoDB connections using a singleton pattern
    to ensure efficient connection pooling.
    """

    def __init__(self) -> None:
        self.client: Optional[MongoClient] = None
        self.db: Optional[Database] = None

    def connect_db(self) -> None:
        """Initialize the connection to the MongoDB cluster."""
        if self.client is None:
            self.client = MongoClient(settings.MONGODB_URL)
            self.db = self.client[settings.DATABASE_NAME]
            print(f"Connected to MongoDB: {settings.DATABASE_NAME}")

    def close_db(self) -> None:
        """Close the database connection."""
        if self.client is not None:
            self.client.close()
            self.client = None
            self.db = None
            print("MongoDB connection closed.")

    def get_collection(self, collection_name: str) -> Collection:
        """Helper to get a specific collection."""
        if self.db is None:
            self.connect_db()

        if self.db is None:
            raise ConnectionError("Database connection is not initialized.")

        return self.db[collection_name]


mongo_db = MongoDB()


def get_db() -> Database:
    """
    Dependency helper to get the database instance.
    Useful for FastAPI dependency injection.
    """
    if mongo_db.db is None:
        mongo_db.connect_db()

    if mongo_db.db is None:
        raise ConnectionError("Database connection is not initialized.")

    return mongo_db.db



if __name__ == "__main__":
    mongo_db.connect_db()