
import uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles


import random

app = FastAPI()

# so fastapi can fetch the style.css
app.mount("/static", StaticFiles(directory="templates"), name="static")


@app.get("/")
def root():
    return {"message":"server is running"}


@app.get("/game")
def serve_frontend():
    return FileResponse("./templates/index.html")


@app.get("/getWord")
def get_Word():
    with open("words.txt", "r") as f:
        words = f.read().splitlines()

    word = random.choice(words) 

    return {"word": word.upper()}


    

if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=8000)
