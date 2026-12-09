"""Service-layer permission checks; never trust role fields from request bodies."""
from fastapi import status

from app.core.constants import OrganizationRole, PlatformRole
from app.core.exceptions import ApiError
from app.db.models.membership import OrganizationMember
from app.db.models.user import User


def ensure_platform_admin(user: User) -> None:
    if user.platform_role != PlatformRole.ADMIN:
        raise ApiError(status.HTTP_403_FORBIDDEN, "forbidden", "Platform administrator required")


def ensure_org_role(
    member: OrganizationMember | None,
    *roles: OrganizationRole,
) -> OrganizationMember:
    if member is None or member.status != "active" or member.role not in roles:
        raise ApiError(status.HTTP_403_FORBIDDEN, "forbidden", "Insufficient organization permissions")
    return member
