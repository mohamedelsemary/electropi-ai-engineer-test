# Section 4 — Model Deployment (Task 4.1)

FastAPI service wrapping a local Ollama model (`qwen2.5:3b`) with streaming support, Docker containerization, and a 10-request concurrency benchmark.

---

##  Architecture Justification
* **FastAPI + Ollama vs. vLLM/TGI:** Ollama is already serving our local model across previous project sections. Adding vLLM for a single-model demo adds infrastructure complexity without benefits. FastAPI acts as a production REST wrapper providing health checks, error isolation, and streaming endpoints.

---

##  Verified Concurrency & Latency Benchmark Results

Ran `python load_test.py --url http://localhost:8000 --concurrency 10` against the Dockerized FastAPI instance running locally:

```text
Concurrency: 10
Wall-clock time for all requests: 34.43s

Time-to-first-token (s):
  min=16.504s  avg=24.543s  max=32.862s

Total request latency (s):
  min=18.334s  avg=26.308s  max=34.425s
```

The high latency at 10 concurrent requests is expected: Ollama serves this model sequentially without batching, so requests queue behind each other (see `WRITEUP.md` for how this changes at 50 concurrent users).

## Setup & Run

1. Make sure Ollama is running locally with the model pulled:
   ```bash
   ollama pull qwen2.5:3b
   ollama serve
   ```
2. Build the image:
   ```bash
   docker build -t quickbite-llm-api .
   ```
3. Run it:
   - **Mac / Windows (Docker Desktop):**
     ```bash
     docker run -p 8000:8000 quickbite-llm-api
     ```
   - **Linux:** `host.docker.internal` isn't resolved automatically, so add:
     ```bash
     docker run -p 8000:8000 --add-host=host.docker.internal:host-gateway quickbite-llm-api
     ```
4. Verify it's up: `curl http://localhost:8000/health`
5. Run the load test: `python load_test.py --url http://localhost:8000 --concurrency 10`
