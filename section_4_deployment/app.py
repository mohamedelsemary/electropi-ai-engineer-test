import json
import os
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

http_client: httpx.AsyncClient | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global http_client
    http_client = httpx.AsyncClient(base_url=OLLAMA_BASE_URL, timeout=120.0)
    yield
    await http_client.aclose()


app = FastAPI(title="QuickBite LLM API", lifespan=lifespan)


class GenerateRequest(BaseModel):
    prompt: str
    model: str = DEFAULT_MODEL


@app.get("/health")
async def health():
    try:
        resp = await http_client.get("/api/tags")
        resp.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=503, 
            detail=f"Ollama unreachable: {exc}")
    return {"status": "ok", "ollama_base_url": OLLAMA_BASE_URL}


@app.post("/generate")
async def generate(req: GenerateRequest):
    try:
        resp = await http_client.post(
            "/api/generate",
            json={"model": req.model, "prompt": req.prompt, "stream": False},
        )
        resp.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Ollama error: {exc}")

    data = resp.json()
    return {"model": req.model, "response": data.get("response", "")}


async def _stream_from_ollama(req: GenerateRequest):
    try:
        async with http_client.stream(
            "POST",
            "/api/generate",
            json={"model": req.model, "prompt": req.prompt, "stream": True},
        ) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if not line:
                    continue
                chunk = json.loads(line)
                token = chunk.get("response", "")
                if token:
                    yield token
                if chunk.get("done"):
                    break
    except httpx.HTTPError as exc:
        yield f"\n[error: upstream Ollama request failed: {exc}]"


@app.post("/generate/stream")
async def generate_stream(req: GenerateRequest):
    return StreamingResponse(
        _stream_from_ollama(req), media_type="text/plain"
    )