from uuid import UUID
from fastapi import APIRouter, status
from app.api.dependencies import CurrentUser, DbSession
from app.schemas.approvals import ApprovalCreate, ApprovalDecision, ApprovalView
from app.services.approval_service import ApprovalService

router = APIRouter(prefix="/teacher/assessment-drafts", tags=["teacher-approval"])

@router.post("", response_model=ApprovalView, status_code=status.HTTP_201_CREATED)
async def request_review(payload: ApprovalCreate, db: DbSession, user: CurrentUser):
    return await ApprovalService(db).request(user, payload.assessment_id)

@router.get("", response_model=list[ApprovalView])
async def approval_queue(course_id: UUID, db: DbSession, user: CurrentUser):
    return await ApprovalService(db).queue(user, course_id)

@router.post("/{approval_id}/approve", response_model=ApprovalView)
async def approve(approval_id: UUID, payload: ApprovalDecision, db: DbSession, user: CurrentUser):
    return await ApprovalService(db).decision(user, approval_id, "approved", payload.comment)

@router.post("/{approval_id}/reject", response_model=ApprovalView)
async def reject(approval_id: UUID, payload: ApprovalDecision, db: DbSession, user: CurrentUser):
    return await ApprovalService(db).decision(user, approval_id, "rejected", payload.comment)
