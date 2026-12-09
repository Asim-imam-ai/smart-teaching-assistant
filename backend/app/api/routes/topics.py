from uuid import UUID

from fastapi import APIRouter

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.topics import TopicCreate, TopicResponse
from app.services.topic_service import TopicService

router = APIRouter(prefix="/topics", tags=["topics"])


@router.post("", response_model=TopicResponse, status_code=201)
async def submit_topics(payload: TopicCreate, db: DbSession, user: CurrentUser):
    return await TopicService(db).submit(user, payload)


@router.get("", response_model=list[TopicResponse])
async def list_topics(db: DbSession, user: CurrentUser):
    return await TopicService(db).list_owned(user)


@router.get("/{topic_id}", response_model=TopicResponse)
async def get_topic(topic_id: UUID, db: DbSession, user: CurrentUser):
    return await TopicService(db).get_owned(user, topic_id)
