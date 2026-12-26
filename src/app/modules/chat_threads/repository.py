from uuid import UUID

from sqlalchemy import select

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules import chat_threads
from app.modules.chat_threads.models import ChatThread


class ChatThreadRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, chatThread: ChatThread):
        self.session.add(chatThread)

    async def list_by_user_id(self, user_id: int):
        threads = await self.session.scalars(
            select(ChatThread)
            .where(ChatThread.user_id == user_id)
            .order_by(ChatThread.updated_at.desc(),
                    ChatThread.created_at.desc()
            )
        )
        return threads.all()

    async def required_owner(self, user_id: int, thread_id: UUID) -> ChatThread | None:
        chat_thread = await self.session.scalar(
            select(ChatThread)
            .where(ChatThread.user_id == user_id, ChatThread.id == thread_id)
        )
        return chat_thread

    async def delete(self, thread: ChatThread) -> None:
        await self.session.delete(thread)


