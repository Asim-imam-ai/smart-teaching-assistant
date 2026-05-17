from pydantic import BaseModel, ConfigDict, EmailStr, Field


class StudentUserSchema(BaseModel):
    """
    Student registration schema.
    """

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    fullname: str = Field(
        ...,
        min_length=3,
        max_length=100
    )

    email: EmailStr

    username: str = Field(
        ...,
        min_length=3,
        max_length=30
    )

    password: str = Field(
        ...,
        min_length=8
    )

    grade: int = Field(
        ...,
        ge=1,
        le=12
    )

    school: str = Field(
        ...,
        min_length=2,
        max_length=100
    )


class TeacherUserSchema(BaseModel):
    """
    Teacher registration schema.
    """

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    fullname: str = Field(
        ...,
        min_length=3,
        max_length=100
    )

    email: EmailStr

    username: str = Field(
        ...,
        min_length=3,
        max_length=30
    )

    password: str = Field(
        ...,
        min_length=8
    )

    school: str = Field(
        ...,
        min_length=2,
        max_length=100
    )