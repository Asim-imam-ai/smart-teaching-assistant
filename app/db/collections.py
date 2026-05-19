from db.mongodb import get_db


db = get_db()

chunk_collection = db["chunks"]