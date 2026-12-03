from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.tenant import Tenant


class TenantRepository:

    def __init__(self, session: AsyncSession):

        self.session = session

    async def create(
        self,
        name: str,
        slug: str,
    ) -> Tenant:

        tenant = Tenant(
            name=name,
            slug=slug,
        )

        self.session.add(tenant)

        await self.session.flush()

        return tenant

    async def get_by_id(self, tenant_id):

        statement = select(Tenant).where(
            Tenant.id == tenant_id
        )

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str):

        statement = select(Tenant).where(
            Tenant.slug == slug
        )

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()

    async def list_all(self):

        statement = select(Tenant).order_by(
            Tenant.created_at.desc()
        )

        result = await self.session.execute(statement)

        return list(result.scalars().all())