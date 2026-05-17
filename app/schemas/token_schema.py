from pydantic import BaseModel


class TokenResponseSchema(BaseModel):
    """
    Authentication token response schema.
    """

    access_token: str
    token_type: str = "bearer"