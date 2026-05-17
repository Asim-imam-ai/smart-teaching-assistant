from pydantic import BaseModel, ConfigDict, Field


class LoginRequestSchema(BaseModel):
    """
    User login request schema.
    """

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    username: str = Field(
        ...,
        min_length=3,
        max_length=30
    )

    password: str = Field(
        ...,
        min_length=8
    )