from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.tenant_repository import TenantRepository


class TenantAlreadyExistsError(Exception):
    pass


class TenantService:

    def __init__(self, session: AsyncSession):

        self.session = session

        self.repository = TenantRepository(session)

    async def create_tenant(
        self,
        name: str,
        slug: str,
    ):

        try:

            async with self.session.begin():

                existing = await self.repository.get_by_slug(
                    slug
                )

                if existing is not None:

                    raise TenantAlreadyExistsError(
                        f"Tenant slug already exists: {slug}"
                    )

                tenant = await self.repository.create(
                    name=name,
                    slug=slug,
                )

            return tenant

        except IntegrityError as exc:

            # 数据库唯一约束是最终防线，
            # 不能只依赖前面的查询。
            raise TenantAlreadyExistsError(
                f"Tenant slug already exists: {slug}"
            ) from exc