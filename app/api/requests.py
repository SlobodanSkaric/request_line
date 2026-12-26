from fastapi import APIRouter, status

from app.api.deps import CurrentUser, SessionDep
from app.schemas.requests import RequestCreate, RequestRead
from app.services.requests import create_request as create_request_service

router = APIRouter(prefix="/requests", tags=["Requests"])

@router.post("", status_code=status.HTTP_201_CREATED, response_model=RequestRead)
async def create_request(payload: RequestCreate, sessions: SessionDep, current_user: CurrentUser) ->RequestRead:
    result = await create_request_service(sessions, data=payload, requester=current_user)
    return RequestRead.model_validate(result)
