from app.common.exceptions import ApplicationError


class ChatThreadNotFoundError(ApplicationError):
    """会话不存在或不属于当前用户"""

    def __init__(self):
        super().__init__(
            "会话不存在或无权访问",
            code="CHAT_THREAD_NOT_FOUND",
            status_code=404,
        )
