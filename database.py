import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
SERVERLESS = bool(os.getenv("VERCEL"))
url = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_URL") or (
    "sqlite:////tmp/krikbuzz.db" if SERVERLESS else "sqlite:///./krikbuzz.db")   # Vercel: only /tmp is writable
for prefix in ("postgres://", "postgresql://"):
    if url.startswith(prefix): url = "postgresql+psycopg://" + url[len(prefix):]
# prepare_threshold=None: pooled Postgres (Neon, Supabase) rejects server-side prepared statements
args = {"check_same_thread": False} if url.startswith("sqlite") else {"prepare_threshold": None}
engine = create_engine(url, connect_args=args, pool_pre_ping=True)
Session = sessionmaker(engine, expire_on_commit=False)
Base = declarative_base()
def get_db():
    with Session() as db:
        yield db
