from fastapi import APIRouter, status

from app.api.deps import CurrentUser, SessionDep
from app.schemas.users import UserCreate, UserRead
from app.services.users import register_user

router = APIRouter(prefix="/users", tags=["users"])

@router.post("", response_model=UserRead ,status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate,  sessions: SessionDep) -> UserRead:
    user = await register_user(sessions, user)
    return UserRead.model_validate(user)


@router.get("/me", response_model=UserRead)
async def read_current_user(current_user: CurrentUser) -> UserRead:
    return UserRead.model_validate(current_user)