import os, uuid
from pathlib import Path
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from .database import Base, engine, get_db
from .models import User, Task, Project, Note, Habit
from .schemas import RegisterIn, LoginIn, TaskIn, ProjectIn, NoteIn, HabitIn, ProfileIn
from .security import hash_password, verify_password, create_token, token_user_id

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Productivity Platform API", version="1.0.0")
origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

def current_user(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Authentication required")
    uid = token_user_id(authorization[7:])
    user = db.get(User, uid) if uid else None
    if not user or not user.is_active:
        raise HTTPException(401, "Invalid or inactive account")
    return user

def admin_user(user: User = Depends(current_user)):
    if user.role != "admin":
        raise HTTPException(403, "Administrator access required")
    return user

def iso(dt):
    # SQLite returns naive datetimes; they are stored as UTC, so mark them explicitly.
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.isoformat()

def as_user(u):
    return {"id":u.id,"email":u.email,"name":u.name,"role":u.role,"is_active":u.is_active,"timezone":u.timezone,"avatar_url":u.avatar_url,"created_at":iso(u.created_at)}

def as_task(x):
    return {"id":x.id,"title":x.title,"description":x.description,"status":x.status,"priority":x.priority,"due_at":x.due_at,"project_id":x.project_id,"created_at":iso(x.created_at),"updated_at":iso(x.updated_at)}

def as_project(x):
    return {"id":x.id,"name":x.name,"description":x.description,"color":x.color,"created_at":iso(x.created_at)}

def as_note(x):
    return {"id":x.id,"title":x.title,"content":x.content,"is_pinned":x.is_pinned,"is_archived":x.is_archived,"created_at":iso(x.created_at),"updated_at":iso(x.updated_at)}

@app.get("/api/health")
def health():
    return {"status":"ok","service":"productivity-platform-api"}

@app.post("/api/auth/register")
def register(data: RegisterIn, db: Session = Depends(get_db)):
    email = data.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "An account with this email already exists")
    user = User(email=email, name=data.name.strip(), password_hash=hash_password(data.password))
    db.add(user); db.commit(); db.refresh(user)
    return {"access_token":create_token(user.id),"token_type":"bearer","user":as_user(user)}

@app.post("/api/auth/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password")
    if not user.is_active:
        raise HTTPException(403, "This account is inactive")
    return {"access_token":create_token(user.id),"token_type":"bearer","user":as_user(user)}

@app.get("/api/me")
def me(user: User = Depends(current_user)):
    return as_user(user)

@app.patch("/api/me")
def update_me(data: ProfileIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    try:
        ZoneInfo(data.timezone)
    except Exception:
        raise HTTPException(400, "Unknown timezone (use an IANA name such as Asia/Kolkata)")
    user.name = data.name.strip(); user.timezone = data.timezone
    db.commit(); db.refresh(user)
    return as_user(user)

@app.post("/api/me/avatar")
async def upload_avatar(file: UploadFile = File(...), user: User = Depends(current_user), db: Session = Depends(get_db)):
    allowed = {"image/png":".png","image/jpeg":".jpg","image/webp":".webp"}
    if file.content_type not in allowed:
        raise HTTPException(400, "Only PNG, JPEG and WebP images are allowed")
    max_bytes = int(os.getenv("MAX_UPLOAD_MB","5")) * 1024 * 1024
    content = await file.read(max_bytes + 1)
    if len(content) > max_bytes:
        raise HTTPException(413, "Image exceeds upload size limit")
    name = f"user-{user.id}-{uuid.uuid4().hex}{allowed[file.content_type]}"
    (UPLOAD_DIR / name).write_bytes(content)
    user.avatar_url = f"/uploads/{name}"
    db.commit()
    return {"avatar_url":user.avatar_url}

@app.get("/api/tasks")
def list_tasks(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(Task).where(Task.owner_id==user.id).order_by(Task.created_at.desc())).all()
    return [as_task(x) for x in rows]

@app.post("/api/tasks")
def create_task(data: TaskIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if data.project_id and not db.scalar(select(Project).where(Project.id==data.project_id, Project.owner_id==user.id)):
        raise HTTPException(404,"Project not found")
    x=Task(owner_id=user.id,**data.model_dump()); db.add(x); db.commit(); db.refresh(x); return as_task(x)

@app.patch("/api/tasks/{task_id}")
def update_task(task_id: int, data: TaskIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    x=db.scalar(select(Task).where(Task.id==task_id,Task.owner_id==user.id))
    if not x: raise HTTPException(404,"Task not found")
    if data.project_id and not db.scalar(select(Project).where(Project.id==data.project_id,Project.owner_id==user.id)): raise HTTPException(404,"Project not found")
    for k,v in data.model_dump(exclude_unset=True).items(): setattr(x,k,v)
    db.commit(); db.refresh(x); return as_task(x)

@app.delete("/api/tasks/{task_id}")
def delete_task(task_id:int,user:User=Depends(current_user),db:Session=Depends(get_db)):
    x=db.scalar(select(Task).where(Task.id==task_id,Task.owner_id==user.id))
    if not x: raise HTTPException(404,"Task not found")
    db.delete(x); db.commit(); return {"success":True}

@app.get("/api/projects")
def list_projects(user:User=Depends(current_user),db:Session=Depends(get_db)):
    return [as_project(x) for x in db.scalars(select(Project).where(Project.owner_id==user.id).order_by(Project.created_at.desc())).all()]

@app.post("/api/projects")
def create_project(data:ProjectIn,user:User=Depends(current_user),db:Session=Depends(get_db)):
    x=Project(owner_id=user.id,**data.model_dump()); db.add(x); db.commit(); db.refresh(x); return as_project(x)

@app.patch("/api/projects/{project_id}")
def update_project(project_id:int,data:ProjectIn,user:User=Depends(current_user),db:Session=Depends(get_db)):
    x=db.scalar(select(Project).where(Project.id==project_id,Project.owner_id==user.id))
    if not x: raise HTTPException(404,"Project not found")
    for k,v in data.model_dump(exclude_unset=True).items(): setattr(x,k,v)
    db.commit(); db.refresh(x); return as_project(x)

@app.delete("/api/projects/{project_id}")
def delete_project(project_id:int,user:User=Depends(current_user),db:Session=Depends(get_db)):
    x=db.scalar(select(Project).where(Project.id==project_id,Project.owner_id==user.id))
    if not x: raise HTTPException(404,"Project not found")
    db.delete(x); db.commit(); return {"success":True}

@app.get("/api/notes")
def list_notes(user:User=Depends(current_user),db:Session=Depends(get_db)):
    return [as_note(x) for x in db.scalars(select(Note).where(Note.owner_id==user.id).order_by(Note.is_pinned.desc(),Note.updated_at.desc())).all()]

@app.post("/api/notes")
def create_note(data:NoteIn,user:User=Depends(current_user),db:Session=Depends(get_db)):
    x=Note(owner_id=user.id,**data.model_dump()); db.add(x); db.commit(); db.refresh(x); return as_note(x)

@app.patch("/api/notes/{note_id}")
def update_note(note_id:int,data:NoteIn,user:User=Depends(current_user),db:Session=Depends(get_db)):
    x=db.scalar(select(Note).where(Note.id==note_id,Note.owner_id==user.id))
    if not x: raise HTTPException(404,"Note not found")
    for k,v in data.model_dump(exclude_unset=True).items(): setattr(x,k,v)
    db.commit(); db.refresh(x); return as_note(x)

@app.delete("/api/notes/{note_id}")
def delete_note(note_id:int,user:User=Depends(current_user),db:Session=Depends(get_db)):
    x=db.scalar(select(Note).where(Note.id==note_id,Note.owner_id==user.id))
    if not x: raise HTTPException(404,"Note not found")
    db.delete(x); db.commit(); return {"success":True}

@app.get("/api/habits")
def list_habits(user:User=Depends(current_user),db:Session=Depends(get_db)):
    rows=db.scalars(select(Habit).where(Habit.owner_id==user.id).order_by(Habit.created_at.desc())).all()
    return [{"id":x.id,"name":x.name,"frequency":x.frequency,"completions":x.completions or []} for x in rows]

@app.post("/api/habits")
def create_habit(data:HabitIn,user:User=Depends(current_user),db:Session=Depends(get_db)):
    x=Habit(owner_id=user.id,**data.model_dump()); db.add(x); db.commit(); db.refresh(x)
    return {"id":x.id,"name":x.name,"frequency":x.frequency,"completions":x.completions or []}

@app.post("/api/habits/{habit_id}/complete")
def complete_habit(habit_id:int,user:User=Depends(current_user),db:Session=Depends(get_db)):
    x=db.scalar(select(Habit).where(Habit.id==habit_id,Habit.owner_id==user.id))
    if not x: raise HTTPException(404,"Habit not found")
    try:
        tz=ZoneInfo(user.timezone)
    except Exception:
        tz=timezone.utc
    day=datetime.now(tz).date().isoformat()
    values=list(x.completions or [])
    if day not in values: values.append(day)
    x.completions=values; db.commit()
    return {"success":True,"completions":values}

@app.delete("/api/habits/{habit_id}")
def delete_habit(habit_id:int,user:User=Depends(current_user),db:Session=Depends(get_db)):
    x=db.scalar(select(Habit).where(Habit.id==habit_id,Habit.owner_id==user.id))
    if not x: raise HTTPException(404,"Habit not found")
    db.delete(x); db.commit(); return {"success":True}

@app.get("/api/dashboard")
def dashboard(user:User=Depends(current_user),db:Session=Depends(get_db)):
    total=db.scalar(select(func.count(Task.id)).where(Task.owner_id==user.id)) or 0
    done=db.scalar(select(func.count(Task.id)).where(Task.owner_id==user.id,Task.status=="completed")) or 0
    notes=db.scalar(select(func.count(Note.id)).where(Note.owner_id==user.id)) or 0
    habits=db.scalar(select(func.count(Habit.id)).where(Habit.owner_id==user.id)) or 0
    return {"total_tasks":total,"completed_tasks":done,"open_tasks":total-done,"notes":notes,"habits":habits}

@app.get("/api/admin/users")
def admin_users(admin:User=Depends(admin_user),db:Session=Depends(get_db)):
    return [{"id":u.id,"email":u.email,"name":u.name,"role":u.role,"is_active":u.is_active,"created_at":iso(u.created_at)} for u in db.scalars(select(User).order_by(User.created_at.desc())).all()]

@app.patch("/api/admin/users/{user_id}/status")
def admin_user_status(user_id:int,active:bool,admin:User=Depends(admin_user),db:Session=Depends(get_db)):
    u=db.get(User,user_id)
    if not u: raise HTTPException(404,"User not found")
    if u.id==admin.id and not active: raise HTTPException(400,"You cannot deactivate your own account")
    u.is_active=active; db.commit()
    return {"success":True,"user_id":u.id,"is_active":u.is_active}
