from fastapi import APIRouter, status

from app.api.deps import SessionDep
from app.schemas import LoginRequest, RefreshRequest, TokenResponse
from app.services import auth as auth_serv

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, sessions: SessionDep) -> TokenResponse:
    return await auth_serv.login(sessions, payload)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(payload: RefreshRequest, sessions: SessionDep) -> TokenResponse:
    return await auth_serv.refresh(sessions, payload.refresh_token)

@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(payload: RefreshRequest, sessions: SessionDep):
     await auth_serv.logout(sessions, payload.refresh_token)