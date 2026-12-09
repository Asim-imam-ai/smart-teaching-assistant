from uuid import UUID

from fastapi import APIRouter

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.organizations import MemberAdd, MemberResponse, OrganizationCreate, OrganizationResponse
from app.services.organization_service import OrganizationService

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.post("", response_model=OrganizationResponse, status_code=201)
async def create_organization(payload: OrganizationCreate, db: DbSession, user: CurrentUser):
    return await OrganizationService(db).create(user, payload)


@router.get("", response_model=list[OrganizationResponse])
async def list_organizations(db: DbSession, user: CurrentUser):
    return await OrganizationService(db).list_for_user(user)


@router.get("/me/memberships", response_model=list[MemberResponse])
async def my_memberships(db: DbSession, user: CurrentUser):
    return await OrganizationService(db).memberships_for_user(user)


@router.post("/{organization_id}/members", response_model=MemberResponse, status_code=201)
async def add_organization_member(
    organization_id: UUID, payload: MemberAdd, db: DbSession, user: CurrentUser,
):
    return await OrganizationService(db).add_member(user, organization_id, payload)
