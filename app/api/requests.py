import uuid

from fastapi import APIRouter, status

from app.api.deps import CurrentUser, SessionDep
from app.schemas.requests import RequestCreate, RequestRead
from app.services.requests import create_request as create_request_service
from app.services.requests import (
    get_request_for_actors as get_request_for_actors_service,
)

router = APIRouter(prefix="/requests", tags=["Requests"])

@router.post("", status_code=status.HTTP_201_CREATED, response_model=RequestRead)
async def create_request(payload: RequestCreate, sessions: SessionDep, current_user: CurrentUser) ->RequestRead:
    result = await create_request_service(sessions, data=payload, requester=current_user)
    return RequestRead.model_validate(result)

@router.get("/{request_id}", status_code=status.HTTP_200_OK, response_model=RequestRead)
async def read_request(request_id: uuid.UUID, session: SessionDep, current_user: CurrentUser) ->RequestRead:
    result = await get_request_for_actors_service(session, request_id=request_id, actor=current_user)
    return RequestRead.model_validate(result)
