import pytest
from uuid import uuid4
from app.services.conversation_service import ConversationService
from app.db.models.conversation import Conversation
from app.db.models.user import User
from app.core.exceptions import ApiError

@pytest.mark.asyncio
async def test_conversation_cross_user_isolation(session_factory):
    async with session_factory() as db:
        first = User(email="first@example.com", password_hash="unused", display_name="First")
        other = User(email="other@example.com", password_hash="unused", display_name="Other")
        db.add_all([first, other]); await db.flush()
        thread = Conversation(owner_id=first.id, title="Secret lesson")
        db.add(thread); await db.commit()
        with pytest.raises(ApiError) as error:
            await ConversationService(db).owned(other, thread.id)
        assert error.value.status_code == 404
