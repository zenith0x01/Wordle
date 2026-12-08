# Wordle Backend

A backend implementation of a Wordle-style word guessing game built using **Python and FastAPI**.

The application generates a random five-letter word for each new game and allows users to submit guesses. Each guess is validated against the target word, returning feedback for every character.

The backend also maintains individual game states, tracks attempts, and determines whether a game has been won or lost.

## Tech Stack

- **Python** – Core application logic
- **FastAPI** – REST API development
- **Pydantic** – Request validation and response models
- **Uvicorn** – ASGI server
- **UUID** – Unique game identification

## Features

- Create a new game with a randomly selected five-letter word.
- Generate a unique `game_id` for every game.
- Validate guesses and return character-level feedback.
- Handle duplicate letters correctly.
- Track the number of attempts.
- Maintain independent game states.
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

### 3. Serve the Frontend

`GET /game`

Serves the game's HTML frontend.

### 4. Root Endpoint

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
├── words.txt
│
└── templates/
    ├── index.html
    ├── style.css
    └── app.js
```

- `main.py` – FastAPI application, game creation, validation logic and game state management.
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

**3. Install dependencies**

```bash
pip install fastapi uvicorn
```

**4. Start the server**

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

- Game states are stored in an in-memory Python dictionary.
- All game data is lost when the server restarts.
- The application currently does not use a persistent database.
- There is no user authentication or account management.
- The application is intended as a learning project, not a production deployment.

## What I Learned

- Designing REST API endpoints using FastAPI.
- Working with Pydantic models for request validation and response structures.
- Managing independent game states using unique identifiers.
- Implementing game logic on the backend.
- Handling duplicate characters in word validation.
- Separating frontend responsibilities from backend game logic.
