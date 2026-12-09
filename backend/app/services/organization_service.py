from uuid import UUID, uuid4
import re

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import OrganizationRole
from app.core.exceptions import ApiError
from app.core.permissions import ensure_org_role, ensure_platform_admin
from app.db.models.audit_event import AuditEvent
from app.db.models.membership import OrganizationMember
from app.db.models.organization import Organization
from app.db.models.user import User
from app.db.repositories.organization_repository import OrganizationRepository
from app.db.repositories.user_repository import UserRepository
from app.schemas.organizations import MemberAdd, OrganizationCreate


class OrganizationService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.organizations = OrganizationRepository(db)
        self.users = UserRepository(db)

    async def create(self, actor: User, data: OrganizationCreate) -> Organization:
        ensure_platform_admin(actor)
        slug_base = re.sub(r"[^a-z0-9]+", "-", data.name.strip().lower()).strip("-")[:60] or "organization"
        organization = Organization(name=data.name.strip(), slug=f"{slug_base}-{uuid4().hex[:10]}", created_by=actor.id)
        self.db.add(organization)
        await self.db.flush()
        self.db.add(OrganizationMember(
            organization_id=organization.id,
            user_id=actor.id,
            role=OrganizationRole.ADMIN,
        ))
        self.db.add(AuditEvent(actor_id=actor.id, organization_id=organization.id,
                               event_type="organization.created", resource_id=organization.id))
        await self.db.commit()
        await self.db.refresh(organization)
        return organization

    async def list_for_user(self, user: User) -> list[Organization]:
        return await self.organizations.list_for_user(user.id)

    async def memberships_for_user(self, actor: User) -> list[OrganizationMember]:
        return await self.organizations.list_memberships(actor.id)

    async def add_member(self, actor: User, organization_id: UUID, data: MemberAdd) -> OrganizationMember:
        organization = await self.organizations.get(organization_id)
        if not organization or organization.status != "active":
            raise ApiError(404, "organization_not_found", "Organization not found")
        actor_member = await self.organizations.get_member(organization_id, actor.id)
        ensure_org_role(actor_member, OrganizationRole.ADMIN)
        user = await self.users.get(data.user_id)
        if not user or user.status != "active":
            raise ApiError(404, "user_not_found", "Active user not found")
        existing = await self.organizations.get_member(organization_id, data.user_id)
        if existing:
            raise ApiError(409, "already_member", "User already belongs to this organization")
        member = OrganizationMember(organization_id=organization_id, user_id=data.user_id, role=data.role)
        self.db.add(member)
        self.db.add(AuditEvent(actor_id=actor.id, organization_id=organization_id,
                               event_type="organization.member_added", resource_id=data.user_id,
                               details={"role": str(data.role)}))
        await self.db.commit()
        await self.db.refresh(member)
        return member
