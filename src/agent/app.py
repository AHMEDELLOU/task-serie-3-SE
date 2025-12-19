from __future__ import annotations

import sys
from pathlib import Path
import logging
import time

from fastapi import FastAPI
from pydantic import BaseModel

# ---------------- PATH FIX (MUST BE FIRST) ----------------
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

# ---------------- PROJECT IMPORTS (AFTER PATH FIX) ----------------
from agent.agent_graph import build_agent
from agent.db import init_db

# ---------------- LOGGING ----------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("ts3-agent")

# ---------------- APP ----------------
app = FastAPI(title="TS3 AI Agent", version="2.0.0")

# init DB once
init_db()

# build agent once
agent = build_agent()


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    response: str
    latency_sec: float


@app.get("/")
def root():
    return {"status": "ok", "message": "TS3 Agent is running"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    start = time.time()

    session_id = request.session_id.strip()
    user_msg = request.message.strip()

    logger.info(f"session={session_id} input={user_msg[:120]}")

    # agent_graph.py handles DB saving (user + assistant)
    result = agent.invoke({"session_id": session_id, "input": user_msg})
    output = result.get("output", "")

    latency = time.time() - start
    logger.info(f"session={session_id} latency={latency:.2f}s")

    return ChatResponse(response=output, latency_sec=round(latency, 3))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("agent.app:app", host="127.0.0.1", port=8000, reload=False)
