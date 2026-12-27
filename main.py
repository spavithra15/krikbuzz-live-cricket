import asyncio, os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import SQLAlchemyError
from database import Base, engine, Session, SERVERLESS
from models import User, Team, Player, Match
from auth import hash_pw
from routes import r
from websocket import router
import simulator

def seed():
    Base.metadata.create_all(engine)
    with Session() as db:
        if not db.get(Match, "demo"):
            teams = []
            for name, logo, p in [("Chennai Chargers", "⚡", "Arun Bala Charan Dinesh Ezhil Farhan Gokul Hari Imran Jeeva Karthik"),
                                  ("Mumbai Mariners", "⚓", "Aditya Bhavin Chirag Dev Eshan Faiz Gaurav Harsh Ishan Jay Kunal")]:
                t = Team(name=name, logo=logo); db.add(t); db.flush(); teams.append(t.id)
                db.add_all(Player(team_id=t.id, name=n) for n in p.split())
            db.add(Match(id="demo", team1_id=teams[0], team2_id=teams[1], venue="Demo Ground", status="Live", running=True))
            db.add(Match(id="next", team1_id=teams[1], team2_id=teams[0], venue="Harbour Oval", status="Upcoming", running=False))
        name, pw = os.getenv("ADMIN_USERNAME"), os.getenv("ADMIN_PASSWORD")
        if name and pw and not db.query(User).filter_by(username=name).first():
            db.add(User(username=name, password=hash_pw(pw), role="admin"))
        db.commit()

@asynccontextmanager
async def lifespan(app):
    try:
        seed()
    except SQLAlchemyError:   # two cold starts seeded at once: the second try finds the data
        seed()
    auto = os.getenv("SIM_AUTO", "1") == "1" and not SERVERLESS
    task = asyncio.create_task(simulator.run()) if auto else None
    yield
    if task: task.cancel()

app = FastAPI(title="Krikbuzz Live", lifespan=lifespan)
app.include_router(r); app.include_router(router)

# Production: serve the built React app from the same server (mounted last, so /api and /ws win)
dist = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
if os.path.isdir(dist):
    app.mount("/", StaticFiles(directory=dist, html=True), name="web")
