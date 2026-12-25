from fastapi import APIRouter
from sqlalchemy.testing.pickleable import User

from app.api.deps import CurrentUser,SessionDep
from app.schemas.request_types import RequestTypeRead
from app.services.request_types import list_request_types

router = APIRouter(prefix="/request-types", tags=["request-types"])

@router.get("", response_model=list[RequestTypeRead])
async def read_request_types(sessions: SessionDep, current_user: CurrentUser) -> list[RequestTypeRead]:
    request_types = await list_request_types(sessions)
    return [RequestTypeRead.model_validate(item) for item in request_types]


