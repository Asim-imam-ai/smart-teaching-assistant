from pydantic import BaseModel, EmailStr


class UserResponseSchema(BaseModel):
    """
    User response schema.
    """

    user_id: str
    fullname: str
    email: EmailStr
    username: str
    role: str


class MessageResponseSchema(BaseModel):
    """
    Generic API response schema.
    """

    message: str