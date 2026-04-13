from dotenv import load_dotenv
from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import asyncio
import uuid
from datetime import datetime
from typing import Dict
from app.langchain_agent import generate_article, rate_article, check_plagiarism

load_dotenv()

app = FastAPI(title="AI Article Generator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


class ArticleRequest(BaseModel):
    article: str


# ─────────────────────────────────────────────────────────────────────────────
# TASK STORAGE
# ─────────────────────────────────────────────────────────────────────────────
tasks: Dict[str, dict] = {}


# ─────────────────────────────────────────────────────────────────────────────
# HEALTH CHECK
# ─────────────────────────────────────────────────────────────────────────────
@app.get("/health")
def health_check():
    return {"status": "ok", "message": "AI Article Generator API is running"}


# ─────────────────────────────────────────────────────────────────────────────
# ASYNC TASK ENDPOINT
# ─────────────────────────────────────────────────────────────────────────────
@app.post("/chat/async")
def chat_async(body: ChatRequest, background_tasks: BackgroundTasks):
    """Start article generation in background."""
    task_id = str(uuid.uuid4())

    tasks[task_id] = {
        "status": "pending",
        "topic": body.message,
        "result": None,
        "error": None,
        "created_at": datetime.now().isoformat()
    }

    def run_task():
        try:
            tasks[task_id]["status"] = "running"
            result = generate_article(body.message)
            tasks[task_id]["status"] = "completed"
            # Handle both dict and Pydantic object
            tasks[task_id]["result"] = result if isinstance(result, dict) else result.model_dump()
        except Exception as e:
            tasks[task_id]["status"] = "failed"
            tasks[task_id]["error"] = str(e)

    background_tasks.add_task(run_task)

    return {
        "task_id": task_id,
        "status": "pending",
        "message": f"Task started. Poll /chat/status/{task_id} for results."
    }


# ─────────────────────────────────────────────────────────────────────────────
# TASK STATUS ENDPOINT
# ─────────────────────────────────────────────────────────────────────────────
@app.get("/chat/status/{task_id}")
def get_task_status(task_id: str):
    """Poll for task status and result."""
    if task_id not in tasks:
        return {"error": "Task not found"}

    task = tasks[task_id]
    return {
        "task_id": task_id,
        "status": task["status"],
        "result": task.get("result"),
        "error": task.get("error"),
        "created_at": task["created_at"]
    }


# ─────────────────────────────────────────────────────────────────────────────
# NON-STREAMING ENDPOINT
# ─────────────────────────────────────────────────────────────────────────────
@app.post("/chat")
async def chat(body: ChatRequest):
    """
    Generate article. Returns: { "article": "..." }
    """
    try:
        loop = asyncio.get_event_loop()
        result = await asyncio.wait_for(
            loop.run_in_executor(None, generate_article, body.message),
            timeout=300
        )
        return result if isinstance(result, dict) else result.model_dump()
    except asyncio.TimeoutError:
        return {"error": "Generation took too long. Try /chat/async endpoint."}
    except Exception as e:
        return {"error": str(e)}


# ─────────────────────────────────────────────────────────────────────────────
# RATING ENDPOINT
# ─────────────────────────────────────────────────────────────────────────────
@app.post("/rate")
async def rate(body: ArticleRequest):
    """
    Rate an article on a scale of 1-10.
    Returns: { "rating": 8 }
    """
    try:
        loop = asyncio.get_event_loop()
        rating = await asyncio.wait_for(
            loop.run_in_executor(None, rate_article, body.article),
            timeout=60
        )
        return rating.model_dump()
    except Exception as e:
        return {"error": str(e)}


# ─────────────────────────────────────────────────────────────────────────────
# PLAGIARISM CHECK ENDPOINT
# ─────────────────────────────────────────────────────────────────────────────
@app.post("/plagiarism")
async def plagiarism(body: ArticleRequest):
    """
    Check an article for plagiarism.
    Returns: { "article": "Plagiarism report..." }
    """
    try:
        loop = asyncio.get_event_loop()
        report = await asyncio.wait_for(
            loop.run_in_executor(None, check_plagiarism, body.article),
            timeout=120
        )
        return report.model_dump()
    except Exception as e:
        return {"error": str(e)}


# ─────────────────────────────────────────────────────────────────────────────
# COMBINED ENDPOINT (Generate + Rate + Plagiarism)
# ─────────────────────────────────────────────────────────────────────────────
@app.post("/generate-full")
async def generate_full(body: ChatRequest):
    """
    Generate article, rate it, and check plagiarism in one call.
    """
    try:
        loop = asyncio.get_event_loop()

        # Step 1: Generate article
        article = await asyncio.wait_for(
            loop.run_in_executor(None, generate_article, body.message),
            timeout=300
        )
        article_text = article.article

        # Step 2: Rate the article
        rating = await asyncio.wait_for(
            loop.run_in_executor(None, rate_article, article_text),
            timeout=60
        )

        # Step 3: Check plagiarism
        plagiarism_report = await asyncio.wait_for(
            loop.run_in_executor(None, check_plagiarism, article_text),
            timeout=120
        )

        return {
            "article": article_text,
            "rating": rating.rating,
            "plagiarism_report": plagiarism_report.article
        }
    except Exception as e:
        return {"error": str(e)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
