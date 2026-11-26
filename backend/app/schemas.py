from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Literal

class RegisterIn(BaseModel):
    email: EmailStr
    name: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=8, max_length=128)

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    description: str = ""
    priority: Literal["low","medium","high","urgent"] = "medium"
    status: Literal["open","completed"] = "open"
    due_at: Optional[str] = None
    project_id: Optional[int] = None

class ProjectIn(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    description: str = ""
    color: str = "#64748b"

class NoteIn(BaseModel):
    title: str = Field(default="Untitled note", max_length=300)
    content: str = ""
    is_pinned: bool = False
    is_archived: bool = False

class HabitIn(BaseModel):
    name: str = Field(min_length=1, max_length=180)
    frequency: str = "daily"

class ProfileIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    timezone: str = "Asia/Kolkata"
