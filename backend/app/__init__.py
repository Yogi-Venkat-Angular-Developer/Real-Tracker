from pathlib import Path
from dotenv import load_dotenv

# Load backend/.env before any module reads os.getenv (database, security, main).
load_dotenv(Path(__file__).resolve().parent.parent / ".env")
