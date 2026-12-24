from datetime import UTC, datetime

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_token,
    refresh_token_expires_at,
    verify_password,
)
from app.models.refresh_tokens import RefreshToken
from app.models.users import Users
from app.schemas.auth import LoginRequest, TokenResponse
from app.services.exceptions import UnauthorizedError
from app.services.users import get_user_by_email


def _token_response(*, access_token: str, refresh_token: str) -> TokenResponse:
    settings = get_settings()
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.access_token_expire_minutes * 60
    )

async def _issue_tokens(sessions: AsyncSession, user: Users) -> TokenResponse:
    access_tokens = create_access_token(user_id=user.id, role=user.role.value)
    raw_refresh = generate_refresh_token()

    sessions.add(
        RefreshToken(
            user_id=user.id,
            token_hash = hash_token(raw_refresh),
            expires_at = refresh_token_expires_at()
        )
    )

    await sessions.commit()
    return _token_response(access_token=access_tokens, refresh_token=raw_refresh)

async def _revoke_all_user_tokens(session: AsyncSession, user_id) -> None:
    now = datetime.now(UTC)
    await session.execute(
        update(RefreshToken)
        .where(
            RefreshToken.user_id == user_id,
            RefreshToken.revoked_at.is_(None),
        )
        .values(revoked_at=now)
    )

async def login(sessions: AsyncSession, data: LoginRequest) -> TokenResponse:
    user = await get_user_by_email(sessions, email=data.email)
    if user is None or not user.is_active:
        raise UnauthorizedError("Invalid credentials")
    if not verify_password(data.password, user.password_hash):
        raise UnauthorizedError("Invalid credentials")
    return await _issue_tokens(sessions, user)

async def refresh(sessions: AsyncSession, row_refresh_token: str) -> TokenResponse:
    digest = hash_token(row_refresh_token)
    result = await sessions.execute(
        select(RefreshToken)
        .where(RefreshToken.token_hash == digest)
        .options(selectinload(RefreshToken.user))
    )

    stored = result.scalar_one_or_none()

    if stored is None:
        raise UnauthorizedError("Invalid refresh token")

    if stored.revoked_at is not None:
        await _revoke_all_user_tokens(sessions, stored.user_id)
        await  sessions.commit()
        raise UnauthorizedError("Refresh token reuse detected")


    if stored.expires_at <= datetime.now(UTC):
       stored.revoked_at = datetime.now(UTC)
       await sessions.commit()
       raise UnauthorizedError("Refresh token expired")


    user = stored.user
    if not user.is_active:
        raise UnauthorizedError("Invalid refresh token")



    # Token rotation: issue a new pair and revoke the previous refresh token.
    new_access_token = create_access_token(user_id=user.id, role=user.role.value)
    new_refresh_token = generate_refresh_token()
    new_row = RefreshToken(
        user_id=user.id,
        token_hash = hash_token(new_refresh_token),
        expires_at = refresh_token_expires_at()
    )



    sessions.add(new_row)
    await sessions.flush()


    stored.revoked_at = datetime.now(UTC)
    stored.replaced_by_id = new_row.id
    await sessions.commit()

    return _token_response(access_token=new_access_token, refresh_token=new_refresh_token)

async def logout(sessions: AsyncSession, raw_refresh_token: str) -> None:
    digest = hash_token(raw_refresh_token)
    result = await sessions.execute(
        select(RefreshToken).where(
            RefreshToken.token_hash == digest,
            RefreshToken.revoked_at.is_(None),
        )
    )

    stored = result.scalar_one_or_none()
    if stored is None:
        return
    stored.revoked_at = datetime.now(UTC)
    await sessions.commit()



