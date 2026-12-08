import logging

from fastapi import APIRouter, HTTPException

from models import ChatRequest
from app.financial_assistant import ask_financial_assistant

router = APIRouter(tags=["AI Assistant"])

logger = logging.getLogger(__name__)


@router.post("/assistant")
def chat(request: ChatRequest):

    try:
        answer = ask_financial_assistant(
            request.question
        )

        return {"answer": answer}

    except Exception:
        logger.error("Financial assistant request failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to process your question"
        )