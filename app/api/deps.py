import uuid
from typing import Annotated

import jwt
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_access_token
from app.db.session import get_session
from app.models.users import Users
from app.services.exceptions import NotFoundError, UnauthorizedError
from app.services.users import get_user_by_id

SessionDep = Annotated[AsyncSession, Depends(get_session)]

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(sessions: SessionDep, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)] ) -> Users:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedError("Not authenticated")

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = uuid.UUID(payload["sub"])
    except(jwt.PyJWTError, KeyError, ValueError) as e:
        raise UnauthorizedError("Invalid or expired access token") from e

    try:
        return await get_user_by_id(sessions, user_id)
    except NotFoundError as e:
        raise UnauthorizedError("Invalid or expired access token") from e








CurrentUser = Annotated[Users, Depends(get_current_user)]
