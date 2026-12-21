"""AI Policy & Deployment Copilot Chat endpoints with session persistence, citations, and feedback."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..models import ChatMessage, ChatSession
from ..schemas import (
    ChatAskRequest,
    ChatAskResponse,
    ChatFeedbackRequest,
    ChatMessageOut,
    ChatSessionOut,
)
from ..services.ai_copilot import answer_copilot_question

router = APIRouter(prefix="/api/chat", tags=["AI Policy Copilot"])


@router.get("/sessions", response_model=list[ChatSessionOut])
def list_sessions(db: Session = Depends(get_db)):
    sessions = (
        db.query(ChatSession)
        .options(selectinload(ChatSession.messages))
        .order_by(ChatSession.updated_at.desc())
        .limit(30)
        .all()
    )
    return sessions


@router.get("/sessions/{session_id}", response_model=ChatSessionOut)
def get_session(session_id: str, db: Session = Depends(get_db)):
    session = (
        db.query(ChatSession)
        .options(selectinload(ChatSession.messages))
        .filter(ChatSession.id == session_id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiên hội thoại.")
    return session


@router.delete("/sessions/{session_id}", status_code=204)
def delete_session(session_id: str, db: Session = Depends(get_db)):
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiên hội thoại.")
    db.delete(session)
    db.commit()


@router.post("/ask", response_model=ChatAskResponse)
async def ask_copilot(payload: ChatAskRequest, db: Session = Depends(get_db)):
    if payload.session_id:
        session = db.query(ChatSession).filter(ChatSession.id == payload.session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Không tìm thấy phiên hội thoại.")
    else:
        title = payload.question.strip()[:80]
        session = ChatSession(
            title=title,
            user_role=payload.user_role,
            department=payload.department,
        )
        db.add(session)
        db.flush()

    user_msg = ChatMessage(
        session_id=session.id,
        role="user",
        content=payload.question.strip(),
    )
    db.add(user_msg)
    db.flush()

    ai_result = await answer_copilot_question(
        db=db,
        question=payload.question,
        user_role=payload.user_role,
        department=payload.department,
        explicit_os=payload.os_platform,
    )

    assistant_msg = ChatMessage(
        session_id=session.id,
        role="assistant",
        content=ai_result["content"],
        intent=ai_result["intent"],
        citations=ai_result["citations"],
        matched_apps=ai_result["matched_apps"],
        checklist=ai_result["checklist"],
        provider_used=ai_result["provider_used"],
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(user_msg)
    db.refresh(assistant_msg)

    return ChatAskResponse(
        session_id=session.id,
        user_message=ChatMessageOut.model_validate(user_msg),
        assistant_message=ChatMessageOut.model_validate(assistant_msg),
    )


@router.post("/messages/{message_id}/feedback", response_model=ChatMessageOut)
def submit_feedback(
    message_id: str,
    payload: ChatFeedbackRequest,
    db: Session = Depends(get_db),
):
    msg = db.query(ChatMessage).filter(ChatMessage.id == message_id).first()
    if not msg:
        raise HTTPException(status_code=404, detail="Không tìm thấy tin nhắn.")
    msg.feedback = payload.feedback
    db.commit()
    db.refresh(msg)
    return ChatMessageOut.model_validate(msg)
