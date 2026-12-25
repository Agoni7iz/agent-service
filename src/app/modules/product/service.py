from ast import List

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.product.models import Product
from app.modules.product.repository import ProductRepository


class ProductService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.respository = ProductRepository(session)

    async def get_all_products(self, category: str | None = None) -> List[Product]:
        return await self.respository.query_by_category(category)
