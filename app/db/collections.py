from db.mongodb import get_db


db = get_db()

chunk_collection = db["chunks"]
chat_history_collection = db["chat_history"]
quizzes_collection = db["quizzes"]
quiz_history_collection = db["quiz_history"]
