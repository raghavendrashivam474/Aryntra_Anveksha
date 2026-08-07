from __future__ import annotations
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database.session import get_db
from backend.schemas.question import ScreeningQuestionSchema
from backend.services.screening_service import ScreeningService

router = APIRouter(prefix="/questions", tags=["questions"])

@router.get("", response_model=list[ScreeningQuestionSchema])
def get_questions(db: Session = Depends(get_db)) -> list[ScreeningQuestionSchema]:
    service = ScreeningService(db)
    questions = service.get_questions()
    return [ScreeningQuestionSchema.model_validate(q.to_dict()) for q in questions]
