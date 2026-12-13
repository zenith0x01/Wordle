
import uvicorn
import random
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from pydantic import BaseModel, Field
from typing import Literal


from database import SessionLocal, createe_game, get_game, save_game

# -------------------------
# PYDANTIC MODELS
# -------------------------

class GameState(BaseModel):
    word: str
    attempts: int = 0
    status: Literal["active", "won", "lost"] = "active"


class GuessRequest(BaseModel):
    guess: str = Field(
        min_length=5,
        max_length=5,
        pattern=r"^[a-zA-Z]{5}$"
    )


class CreateGameResponse(BaseModel):
    game_id: str
    status: str
    attempts_remaining: int


class GuessResponse(BaseModel):
    result: list[int]
    attempts: int
    attempts_remaining: int
    status: str


# -------------------------
# FASTAPI
# -------------------------

app = FastAPI()

app.mount(
    "/static",
    StaticFiles(directory="templates"),
    name="static"
)


@app.get("/")
def root():
    return {"message": "Server is running"}


@app.get("/game")
def serve_frontend():
    return FileResponse("./templates/index.html")



# -------------------------
# CREATE GAME
# -------------------------

@app.post("/games", response_model=CreateGameResponse)
def create_game():

    game_id = str(uuid.uuid4())

    words_path = Path(__file__).with_name("words.txt")
    with words_path.open("r", encoding="utf-8") as f:
        words = [
            word.strip().upper()
            for word in f.read().splitlines()
            if len(word.strip()) == 5 and word.strip().isalpha()
        ]

    if not words:
        raise HTTPException(status_code=500, detail="No valid words are available")

    word = random.choice(words)

    print(word)
    
    db = SessionLocal()
    try:
        createe_game(db=db, game_id=game_id, word=word)
    finally:
        db.close()
        

    return CreateGameResponse(
        game_id=game_id,
        status="active",
        attempts_remaining=6
    )


# -------------------------
# GET GAME ANSWER
# -------------------------

@app.get("/games/{game_id}", response_model=GameState)
def get_game_state(game_id: str):
    db = SessionLocal()
    try:
        state = get_game(db, game_id)
    finally:
        db.close()

    if state is None:
        raise HTTPException(
            status_code=404,
            detail="Game not found"
        )

    if state["status"] != "lost":
        raise HTTPException(
            status_code=400,
            detail="The answer is only available after the game is lost"
        )

    return GameState(**state)


# -------------------------
# SUBMIT GUESS
# -------------------------

@app.post(
    "/games/{game_id}/guess",
    response_model=GuessResponse
)
def validateword(game_id: str, data: GuessRequest):

    db = SessionLocal()
    state = get_game(db, game_id)

    if state is None:
        db.close()
        raise HTTPException(
            status_code=404,
            detail="Game not found"
        )

    if state["status"] != "active":
        db.close()
        raise HTTPException(
            status_code=400,
            detail="Game is already over"
        )

    guess = data.guess.upper()
    word = state["word"].upper()
    arr = [0] * 5
    remaining = list(word)

    # First pass: Green letters
    for i in range(5):

        if guess[i] == word[i]:
            arr[i] = 2
            remaining[i] = None

    # Second pass: Yellow letters
    for i in range(5):

        if arr[i] == 0 and guess[i] in remaining:

            arr[i] = 1
            remaining[remaining.index(guess[i])] = None

    # Update game state
    state["attempts"] += 1

    if all(value == 2 for value in arr):
        state["status"] = "won"

    elif state["attempts"] == 6:
        state["status"] = "lost"

    try:
        save_game(db, game_id, state)
    finally:
        db.close()

    return GuessResponse(
        result=arr,
        attempts=state["attempts"],
        attempts_remaining=6 - state["attempts"],
        status=state["status"]
    )


if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=8000)
