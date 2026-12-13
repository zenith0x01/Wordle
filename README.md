# Wordle Backend

A backend implementation of a Wordle-style word guessing game built using **Python and FastAPI**.

The application generates a random five-letter word for each new game and allows users to submit guesses. Each guess is validated against the target word, returning feedback for every character.

The backend also maintains individual game states, tracks attempts, and determines whether a game has been won or lost.

## Tech Stack

- **Python** – Core application logic
- **FastAPI** – REST API development
- **Pydantic** – Request validation and response models
- **Uvicorn** – ASGI server
- **SQLAlchemy** – Database access and game persistence
- **PostgreSQL** – Persistent game storage
- **UUID** – Unique game identification

## Features

- Create a new game with a randomly selected five-letter word.
- Generate a unique `game_id` for every game.
- Validate guesses and return character-level feedback.
- Handle duplicate letters correctly.
- Track the number of attempts.
- Store independent game states in PostgreSQL.
- Preserve games, attempts, and status across server restarts.
- Automatically determine win/loss conditions.
- Reject invalid guesses and requests for completed games.

## How Wordle Validation Works

Each character in the submitted guess receives one of three values:

| Value | Meaning |
|---|---|
| `2` | Correct letter in the correct position (Green) |
| `1` | Correct letter in the wrong position (Yellow) |
| `0` | Letter does not exist in the target word (Gray) |

The validation algorithm uses two passes:

1. **Green pass:** Checks for exact character matches and marks those positions.
2. **Yellow pass:** Checks the remaining unmatched characters against the remaining letters in the target word.

This two-pass approach prevents duplicate letters from being incorrectly marked as present.

## API Endpoints

### 1. Create a Game

`POST /games`

Creates a new game and generates a random five-letter target word.

**Response:**

```json
{
    "game_id": "550e8400-e29b-41d4-a716-446655440000",
    "status": "active",
    "attempts_remaining": 6
}
```

The `game_id` is required for submitting guesses to that particular game.

### 2. Submit a Guess

`POST /games/{game_id}/guess`

Submits a five-letter word for validation.

**Request Body:**

```json
{
    "guess": "CRANE"
}
```

**Response:**

```json
{
    "result": [2, 1, 0, 2, 0],
    "attempts": 1,
    "attempts_remaining": 5,
    "status": "active"
}
```

The `result` array contains the validation result for each character.

### 3. Get the Answer After a Loss

`GET /games/{game_id}`

Returns the game state, including the answer, after the player has used all six attempts.

**Response:**

```json
{
    "word": "CRANE",
    "attempts": 6,
    "status": "lost"
}
```

Returns `404` if the game does not exist and `400` if the game has not been lost.

### 4. Serve the Frontend

`GET /game`

Serves the game's HTML frontend.

### 5. Root Endpoint

`GET /`

Returns a basic message to confirm that the server is running.

## Game Rules

- Each game has a randomly selected five-letter target word.
- A player gets a maximum of **6 attempts**.
- Each guess must contain exactly five alphabetic characters.
- A game ends when the player guesses the correct word or exhausts all six attempts.
- Completed games cannot accept additional guesses.
- Every game maintains its own independent state.

## Project Structure

```text
wordle/
│
├── main.py
├── database.py
├── requirements.txt
├── words.txt
│
└── templates/
    ├── index.html
    ├── style.css
```

- `main.py` – FastAPI application, game creation, and guess validation.
- `database.py` – SQLAlchemy model and database operations for game state.
- `requirements.txt` – Python dependencies.
- `words.txt` – Collection of five-letter words used to generate target words.
- `templates/` – Frontend files served by FastAPI.

## Setup and Installation

**1. Clone the repository**

```bash
git clone <your-repository-url>
cd wordle
```

**2. Create a virtual environment**

```bash
python -m venv venv
```

Activate it:

Windows:

```bash
venv\Scripts\activate
```

Linux/macOS:

```bash
source venv/bin/activate
```

**3. Create a PostgreSQL database**

Create a PostgreSQL database named `urlsho`, or set `DATABASE_URL` to point to a database you have created. The default connection URL is:

```text
postgresql+psycopg://postgres:postgres@localhost:5432/urlsho
```

For example, in PowerShell, configure a different database connection with:

```powershell
$env:DATABASE_URL = "postgresql+psycopg://<user>:<password>@localhost:5432/<database>"
```

The application creates its `games` table the first time a game is created.

**4. Install dependencies**

```bash
pip install -r requirements.txt
```

**5. Start the server**

```bash
python main.py
```

The application will run at:

`http://localhost:8000`

Open the frontend at:

`http://localhost:8000/game`

FastAPI interactive API documentation is available at:

`http://localhost:8000/docs`

## Current Limitations

- The database must be running and accessible using `DATABASE_URL`.
- There is no user authentication or account management.
- The application is intended as a learning project, not a production deployment.

## What I Learned

- Designing REST API endpoints using FastAPI.
- Working with Pydantic models for request validation and response structures.
- Persisting independent game states with SQLAlchemy and PostgreSQL.
- Implementing game logic on the backend.
- Handling duplicate characters in word validation.
- Separating frontend responsibilities from backend game logic.
