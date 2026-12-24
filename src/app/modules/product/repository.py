from ast import List

import select

from psycopg.types import none
from sqlalchemy.ext.asyncio.session import AsyncSession

from .models import Product


class ProductRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def query_by_category(self, category: str | None = none) -> list[Product]                                                                                                                                                                                                                                                                                     :
        condition = [Product.status == "active"]
        if category:
            condition.append(Product.category == category)
        result = await self.session.execute(
            select(Product)
            .where(*condition)
            .order_by(Product.id.asc())
        )
        return result.scalars().all()
