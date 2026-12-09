from uuid import UUID

def namespace_for(organization_id: UUID | None, owner_id: UUID) -> str:
    # Private user collections never share a namespace with organization-wide content.
    return f"org-{organization_id}" if organization_id else f"private-{owner_id}"

def vector_id(document_id: UUID, version: int, index: int) -> str:
    return f"{document_id}:{version}:{index}"
