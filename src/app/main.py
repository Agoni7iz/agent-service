from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from starlette.responses import JSONResponse

from app.common.exceptions import ApplicationError
from app.core import config
from app.core.logging import configure_logging, get_logger
from app.modules.chat_threads.router import router as chat_thread_router
from app.modules.product.router import router as product_router

# 日志配置
configure_logging(config.settings.logging.level)
# 获取日志记录器
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("项目启动中，正在初始化...")
    from app.infra.database import check_database, close_database

    try:
        # 1. 导入数据库管理函数，完成初始化
        await check_database()

        yield
    finally:
        # 2. 关闭数据库连接池
        logger.info("应用关闭中...")
        await close_database()


# 初始化FastAPI
app = FastAPI(
    title=config.settings.app.name,
    debug=config.settings.app.debug,
    lifespan=lifespan,
)


# 异常处理通用函数
@app.exception_handler(ApplicationError)
def handle_exception(request: Request, exc: ApplicationError):
    logger.error(f"处理异常，请求路径{request.url}，异常信息：{exc}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code":exc.code,
            "message":exc.message,
        }
    )


# 注册产品模块路由，否则 FastAPI 不会提供产品接口。
app.include_router(product_router)
app.include_router(chat_thread_router)


# 测试接口，健康检查
@app.get("/healthy", summary="Health")
async def healthy() -> dict[str, str]:
    logger.info("健康接口可正常使用")
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=config.settings.app.host,
        port=config.settings.app.port,
        reload=False,
    )
