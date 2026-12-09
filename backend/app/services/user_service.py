from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ApiError
from app.db.repositories.user_repository import UserRepository
from app.db.models.user import User


class UserService:
    def __init__(self, db: AsyncSession):
        self.users = UserRepository(db)

    async def get_active(self, user_id: UUID) -> User:
        user = await self.users.get(user_id)
        if not user or user.status != "active":
            raise ApiError(404, "user_not_found", "Active user not found")
        return user
