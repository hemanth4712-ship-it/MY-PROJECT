from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.operations import AssistantChatRequest, AssistantChatResponse
from app.services.assistant_service import ask_resq_command_ai

router = APIRouter(prefix="/assistant", tags=["RESQ Command AI"])


@router.post("/chat", response_model=AssistantChatResponse)
def chat_with_command_ai(
    payload: AssistantChatRequest,
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AssistantChatResponse:
    result = ask_resq_command_ai(
        db,
        message=payload.message,
        history=[h.model_dump() for h in payload.history],
    )
    return AssistantChatResponse(**result)
