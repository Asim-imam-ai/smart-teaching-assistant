from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.membership import OrganizationMember
from app.db.models.organization import Organization


class OrganizationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, organization_id: UUID) -> Organization | None:
        return await self.db.get(Organization, organization_id)

    async def get_member(self, organization_id: UUID, user_id: UUID) -> OrganizationMember | None:
        return await self.db.scalar(
            select(OrganizationMember).where(
                OrganizationMember.organization_id == organization_id,
                OrganizationMember.user_id == user_id,
            )
        )

    async def list_for_user(self, user_id: UUID) -> list[Organization]:
        statement = (
            select(Organization)
            .join(OrganizationMember, OrganizationMember.organization_id == Organization.id)
            .where(OrganizationMember.user_id == user_id, OrganizationMember.status == "active")
            .order_by(Organization.created_at.desc())
        )
        return list((await self.db.scalars(statement)).all())

    async def list_memberships(self, user_id: UUID) -> list[OrganizationMember]:
        statement = select(OrganizationMember).where(
            OrganizationMember.user_id == user_id,
            OrganizationMember.status == "active",
        ).order_by(OrganizationMember.created_at.desc())
        return list((await self.db.scalars(statement)).all())
