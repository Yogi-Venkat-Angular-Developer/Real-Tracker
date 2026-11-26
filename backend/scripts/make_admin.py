import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.database import SessionLocal
from app.models import User
from sqlalchemy import select
if len(sys.argv) != 2:
    raise SystemExit("Usage: python scripts/make_admin.py email@example.com")
db=SessionLocal()
try:
    user=db.scalar(select(User).where(User.email==sys.argv[1].lower()))
    if not user: raise SystemExit("User not found. Register first.")
    user.role="admin"; db.commit()
    print(f"{user.email} is now an administrator.")
finally:
    db.close()
