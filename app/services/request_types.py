from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.request_types import RequestTypes


async def list_request_types(sessions: AsyncSession) -> list[RequestTypes]:
    result = await  sessions.execute(
        select(RequestTypes)
        .where(RequestTypes.is_active.is_(True))
        .order_by(RequestTypes.name)
    )

    return list(result.scalars().all())
