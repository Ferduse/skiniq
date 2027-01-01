from fastapi import FastAPI
from pydantic import BaseModel
from fastapi import APIRouter
from rag import analyze_with_rag, embed_ingredients, collection
from fastapi.middleware.cors import CORSMiddleware
from routine import build_routine, RoutineRequest
from contextlib import asynccontextmanager 

# Runs once when the server starts, before it takes any requests.
# ChromaDB only keeps data in memory, so it's empty after every restart.
@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        # If ChromaDB is empty, load the ingredients from Supabase
        if collection.count() == 0:
            embed_ingredients()
        print("Ingredients loaded:", collection.count())
    except Exception as e:
        # If loading fails, log it and keep the site running
        print("Could not load ingredients:", e)
    yield  # The server starts taking requests here

app = FastAPI(lifespan=lifespan)
router = APIRouter()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://skiniq-plum.vercel.app"
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok", "project": "SkinIQ"}

@app.get("/version")
def version():
    return {"version": "0.1.0", "description": "SkinIQ API — AI skincare analyzer"}

# To receive Data
class AnalyzeRequest(BaseModel):
    prompt: str
    
@app.post("/analyze")
def analyze(request: AnalyzeRequest):
    return {"response": analyze_with_rag(request.prompt)}

@app.post("/routine")
def routine(request: RoutineRequest):
    return {"response": build_routine(request)}