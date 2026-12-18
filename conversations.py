
import uuid

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field

from auth import supabase, get_user_from_token

router = APIRouter()
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    user_id = get_user_from_token(credentials.credentials)

    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid or expired session")

    return user_id


class ConversationData(BaseModel):
    id: str
    title: str = "New conversation"
    messages: list[dict] = Field(default_factory=list)


@router.get("/conversations")
def get_conversations(user_id: int = Depends(get_current_user)):
    result = (
        supabase.table("conversations")
        .select("*")
        .eq("user_id", user_id)
        .order("updated_at", desc=True)
        .execute()
    )

    return result.data


@router.post("/conversations")
def save_conversation(
    conversation: ConversationData,
    user_id: int = Depends(get_current_user)
):
    try:
        uuid.UUID(conversation.id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid conversation ID")

    existing = (
        supabase.table("conversations")
        .select("id")
        .eq("id", conversation.id)
        .eq("user_id", user_id)
        .limit(1)
        .execute()
    )

    data = {
        "title": conversation.title,
        "messages": conversation.messages,
        "updated_at": __import__("datetime").datetime.now(
    __import__("datetime").timezone.utc
).isoformat()
    }

    if existing.data:
        result = (
            supabase.table("conversations")
            .update(data)
            .eq("id", conversation.id)
            .eq("user_id", user_id)
            .execute()
        )
    else:
        data.update({
            "id": conversation.id,
            "user_id": user_id
        })
        result = (
            supabase.table("conversations")
            .insert(data)
            .execute()
        )

    return {"message": "Conversation saved", "data": result.data}


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: str,
    user_id: int = Depends(get_current_user)
):
    result = (
        supabase.table("conversations")
        .delete()
        .eq("id", conversation_id)
        .eq("user_id", user_id)
        .execute()
    )

    return {"message": "Conversation deleted"}
