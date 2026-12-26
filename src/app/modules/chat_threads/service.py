from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from .expections import ChatThreadNotFoundError
from .models import ChatThread
from .repository import ChatThreadRepository


class ChatThreadService:
    def __init__(self, session: AsyncSession):
        self.title = None
        self.session = session
        self.repository = ChatThreadRepository(self.session)

    async def add(self, user_id: int, title: str):
        async with self.session.begin():
            chat_thread = ChatThread(user_id=user_id, title=title)
            await self.repository.add(chat_thread)
            return chat_thread

    async def list_by_user(self, user_id: int):
        return await self.repository.list_by_user_id(user_id)

    async def rename(self,
                     user_id: int,
                     thread_id: UUID,
                     title: str
                     ) -> ChatThread:
        async with self.session.begin():
            chat_thread = await self.repository.required_owner(user_id, thread_id)
            if not chat_thread:
                raise ChatThreadNotFoundError()

            chat_thread.title = title
            await self.session.flush()
            await self.session.refresh(chat_thread)
            return chat_thread


    async def delete(
            self,
            user_id: int,
            thread_id: UUID,
    ) -> None:
        async with self.session.begin():
            thread = await self.repository.required_owner(user_id, thread_id)
            if thread is None:
                raise ChatThreadNotFoundError()

            await self.repository.delete(thread)
