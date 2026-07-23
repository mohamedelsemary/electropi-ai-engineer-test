import os
from livekit.plugins import openai
from dotenv import load_dotenv

load_dotenv()

def build_llm() -> openai.LLM:
    
    return openai.LLM.with_ollama(
        model=os.getenv("OLLAMA_MODEL", "qwen2.5:3b"),
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
    )