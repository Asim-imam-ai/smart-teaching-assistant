# from typing import Any, Dict
# from fastapi import APIRouter, Depends, HTTPException, status
# from fastapi.security import HTTPBasic, HTTPBasicCredentials
# from schemas.auth_schema import StudentUserSchema, TeacherUserSchema
# from schemas.response_schema import MessageResponseSchema, UserResponseSchema
# from schemas.login_schema import LoginRequestSchema
# from core.security import hash_password, verify_password
# from db.mongodb import get_db
# from core.config import settings

# router = APIRouter(prefix="/auth", tags=["Authentication"])
# security = HTTPBasic()

# def authenticate_user(credentials: HTTPBasicCredentials = Depends(security), db = Depends(get_db)) -> Dict[str, Any]:
#     """Authenticate user using HTTP Basic Authentication."""
#     users_collection = db["users"]
#     user = users_collection.find_one({"username": credentials.username})
#     if not user:
#         raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
#     is_valid_password = verify_password(credentials.password, user.get("password", ""))
#     if not is_valid_password:
#         raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
#     return {
#         "user_id": str(user.get("_id")),
#         "username": user.get("username"),
#         "email": user.get("email"),
#         "role": user.get("role"),
#         "grade": user.get("grade")
#     }

# @router.post("/signup/student", response_model=MessageResponseSchema, status_code=status.HTTP_201_CREATED)
# def signup_student(payload: StudentUserSchema, db = Depends(get_db)) -> MessageResponseSchema:
#     """Register a new student account."""
#     users_collection = db["users"]
#     existing_user = users_collection.find_one({"$or": [{"username": payload.username}, {"email": payload.email}]})
#     if existing_user:
#         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username or email already exists")
#     hashed_password = hash_password(payload.password)
#     student_document = {
#         "fullname": payload.fullname,
#         "email": payload.email,
#         "username": payload.username,
#         "password": hashed_password,
#         "role": "Student",
#         "grade": payload.grade,
#         "school": payload.school
#     }
#     users_collection.insert_one(student_document)
#     return MessageResponseSchema(message="Student account created successfully")

# @router.post("/signup/teacher", response_model=MessageResponseSchema, status_code=status.HTTP_201_CREATED)
# def signup_teacher(payload: TeacherUserSchema, db = Depends(get_db)) -> MessageResponseSchema:
#     """Register a new teacher account."""
#     users_collection = db["users"]
#     existing_user = users_collection.find_one({"$or": [{"username": payload.username}, {"email": payload.email}]})
#     if existing_user:
#         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username or email already exists")
#     hashed_password = hash_password(payload.password)
#     teacher_document = {
#         "fullname": payload.fullname,
#         "email": payload.email,
#         "username": payload.username,
#         "password": hashed_password,
#         "role": "Teacher",
#         "school": payload.school
#     }
#     users_collection.insert_one(teacher_document)
#     return MessageResponseSchema(message="Teacher account created successfully")

# @router.post("/login", response_model=UserResponseSchema)
# def login(current_user: Dict[str, Any] = Depends(authenticate_user)) -> UserResponseSchema:
#     """Authenticate and login user."""
#     return UserResponseSchema(
#         user_id=current_user["user_id"],
#         fullname=current_user["fullname"],
#         email=current_user["email"],
#         username=current_user["username"],
#         role=current_user["role"]
#     )



from typing import Any, Dict
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from core.security import hash_password, verify_password
from db.mongodb import get_db
from schemas.auth_schema import StudentUserSchema, TeacherUserSchema
from schemas.login_schema import LoginRequestSchema
from schemas.response_schema import MessageResponseSchema, UserResponseSchema

router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBasic()

def authenticate_user(credentials: HTTPBasicCredentials = Depends(security), db=Depends(get_db)) -> Dict[str, Any]:
    users_collection = db["users"]
    user = users_collection.find_one({"username": credentials.username})
    
    if not user or not verify_password(credentials.password, user.get("password", "")):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
        
    return {
        "user_id": str(user.get("_id")),
        "fullname": user.get("fullname"),
        "email": user.get("email"),
        "username": user.get("username"),
        "role": user.get("role"),
        "grade": user.get("grade")
    }

@router.post("/signup/student", response_model=MessageResponseSchema, status_code=status.HTTP_201_CREATED)
def signup_student(payload: StudentUserSchema, db=Depends(get_db)) -> MessageResponseSchema:
    users_collection = db["users"]
    if users_collection.find_one({"$or": [{"username": payload.username}, {"email": payload.email}]}):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username or email already exists")

    student_document = {
        "fullname": payload.fullname, "email": payload.email, "username": payload.username,
        "password": hash_password(payload.password), "role": "Student", "grade": payload.grade, "school": payload.school
    }
    users_collection.insert_one(student_document)
    return MessageResponseSchema(message="Student account created successfully")

@router.post("/signup/teacher", response_model=MessageResponseSchema, status_code=status.HTTP_201_CREATED)
def signup_teacher(payload: TeacherUserSchema, db=Depends(get_db)) -> MessageResponseSchema:
    users_collection = db["users"]
    if users_collection.find_one({"$or": [{"username": payload.username}, {"email": payload.email}]}):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username or email already exists")

    teacher_document = {
        "fullname": payload.fullname, "email": payload.email, "username": payload.username,
        "password": hash_password(payload.password), "role": "Teacher", "school": payload.school
    }
    users_collection.insert_one(teacher_document)
    return MessageResponseSchema(message="Teacher account created successfully")

@router.post("/login", response_model=UserResponseSchema, status_code=status.HTTP_200_OK)
def login(current_user: Dict[str, Any] = Depends(authenticate_user)) -> UserResponseSchema:
    return UserResponseSchema(
        user_id=current_user["user_id"], fullname=current_user["fullname"],
        email=current_user["email"], username=current_user["username"], role=current_user["role"]
    )