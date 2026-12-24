from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from app.core import config
from app.core.logging import configure_logging, get_logger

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
