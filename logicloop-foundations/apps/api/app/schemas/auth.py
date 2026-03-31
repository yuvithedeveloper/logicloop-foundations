from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class AuthSyncRequest(BaseModel):
    supabase_user_id: UUID
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=100)
