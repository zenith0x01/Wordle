import json
import os

from sqlalchemy import Column, String, create_engine
from sqlalchemy.orm import Session as DBSession
from sqlalchemy.orm import declarative_base, sessionmaker


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5432/urlsho",
)

if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgresql://",
        "postgresql+psycopg://",
        1
    )

engine = create_engine(DATABASE_URL)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class payload(Base):
    __tablename__ = "games"

    gameid = Column(String(255), primary_key=True)
    gamedetails = Column(String(255), nullable=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def createe_game(db: DBSession, game_id: str, word: str) -> payload:
    if not isinstance(word, str) or len(word) != 5 or not word.isalpha():
        raise ValueError("word must contain exactly five alphabetic characters")

    Base.metadata.create_all(bind=db.get_bind())

    state = {"word": word.upper(), "attempts": 0, "status": "active"}
    db_row = db.get(payload, game_id)
    if db_row is None:
        db_row = payload(gameid=game_id, gamedetails=json.dumps(state))
        db.add(db_row)
    else:
        db_row.gamedetails = json.dumps(state)

    try:
        db.commit()
        db.refresh(db_row)
    except Exception:
        db.rollback()
        raise

    return db_row


def get_game(db: DBSession, game_id: str) -> dict | None:
    db_row = db.get(payload, game_id)
    if db_row is None:
        return None

    try:
        state = json.loads(db_row.gamedetails)
    except (json.JSONDecodeError, TypeError):
        state = {"word": db_row.gamedetails.upper(), "attempts": 0, "status": "active"}

    if not isinstance(state, dict):
        raise ValueError("Stored game state is invalid")

    return state


def save_game(db: DBSession, game_id: str, state: dict) -> payload:
    db_row = db.get(payload, game_id)
    if db_row is None:
        raise ValueError("Game not found")

    db_row.gamedetails = json.dumps(state)
    try:
        db.commit()
        db.refresh(db_row)
    except Exception:
        db.rollback()
        raise

    return db_row