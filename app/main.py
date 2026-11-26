# from fastapi import FastAPI

# app = FastAPI()


# @app.get("/")
# async def root():
#     return {"message": "Hello World"}

from fastapi import FastAPI
from pydantic import BaseModel, Field
from app.inference import generate
import logging
import threading


# prevent concurrent threads
lock = threading.Lock()
#  log
logger = logging.getLogger(__name__)

app = FastAPI(
    title="TinyStories 70M API",
    version="1.0.0"
)

@app.get("/")
def root():
    return {
        "name": "TinyStories 70M",
        "status": "online"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }

class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=300)
    max_tokens: int = Field(default=150, ge=1, le=256)

from fastapi import FastAPI, HTTPException

@app.post("/generate")
def generate_text(request: GenerateRequest):
    try:
        with lock:
            result = generate(
                prompt=request.prompt,
                max_tokens=request.max_tokens
            )
    except ValueError:
        raise HTTPException(status_code=400, detail="Prompt too long for the model's context window")

    return {"generated_text": result}

