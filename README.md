# Electro Pi — AI Engineer Technical Test

Submission for the AI Engineer (Mid-Level) practical assessment. Covers all 4 required sections plus write-ups. **Section 1.2 (bonus) is not attempted.**

```
.
├── section_1_livekit/        # Task 1.1 — LiveKit voice agent with tool-calling
├── section_2_rag/            # Task 2.1 — LangChain RAG pipeline
├── section3_quantization/    # Task 3.1 — Full-precision vs. 4-bit quantization
├── section_4_deployment/    # Task 4.1 — FastAPI + Docker model deployment
└── README.md                 # you are here
```

Each section is self-contained: its own `requirements.txt`, its own `README.md` (setup + how to run that section specifically), and its own `WRITEUP.md` (the half-page reasoning answer required by the assignment). This top-level README is the fastest path to running everything; the per-section README has more detail if something doesn't work.

---

## 0. One-time global setup (~5 min)

Everything runs locally against **Ollama**, so it's the only shared dependency across sections.

```bash
# Install Ollama: https://ollama.com/download
ollama serve &                      # keep this running in the background

# Pull the models used across sections
ollama pull qwen2.5:3b              # Sections 1, 2, 4
ollama pull nomic-embed-text        # Section 2 (embeddings)
```

Python **3.10+** is required. Recommended: one virtual environment per section (each has different, non-overlapping dependencies), to avoid version conflicts between `livekit-agents`, `langchain`, and `transformers`/`bitsandbytes`.

```bash
python3 -m venv .venv && source .venv/bin/activate   # repeat per section below
```

Section 3 additionally needs a **CUDA GPU** for the 4-bit `bitsandbytes` run (a free Colab T4 is enough — see `section3_quantization/README.md` for the exact notebook-based flow used to produce the committed results).

---

## 1. Section 1 — LiveKit Agents (~2 min to run)

```bash
cd section_1_livekit
pip install -r requirements.txt
cd ..
python -m section_1_livekit.main
```
Run from **this repo's root** (not from inside `section_1_livekit/`), since it's invoked as a package. Type a message like `What's the status of order A1002?` to see the agent call the `get_order_status` tool live. Every session is automatically saved to `section_1_livekit/transcript.log` — that file is the required proof that the LLM invokes the tool, so no screen recording is needed.

## 2. Section 2 — LangChain RAG (~2 min to run)

```bash
cd section_2_rag
pip install -r requirements.txt
python ingest.py     # one-time: builds chroma_db/ from data/*.md
python query.py       # runs the 3 example questions, prints + saves results
cd ..
```
Answers and citations are printed to the terminal and also saved to `section_2_rag/example_qa_results.md`.

## 3. Section 3 — Quantization (GPU required; no live run needed to review)

Results are already committed under `section3_quantization/results/` (raw outputs + `results.json`) from a prior run on a Colab T4 GPU. To reproduce:
```bash
cd section3_quantization
pip install -r requirements.txt
python benchmark.py     # ~10-15 min on a T4; needs a CUDA GPU
python summarize.py     # regenerates the trade-off table from results.json
cd ..
```

## 4. Section 4 — Model Deployment (~3 min to run)

```bash
cd section_4_deployment
docker build -t quickbite-llm-api .

# Mac / Windows (Docker Desktop):
docker run -p 8000:8000 quickbite-llm-api

# Linux (host.docker.internal isn't auto-resolved):
docker run -p 8000:8000 --add-host=host.docker.internal:host-gateway quickbite-llm-api
```
Verify: `curl http://localhost:8000/health`. Then run the concurrency benchmark:
```bash
python load_test.py --url http://localhost:8000 --concurrency 10
cd ..
```

---

## Write-ups

Each section's half-page write-up lives in its own `WRITEUP.md`:
- `section_1_livekit/WRITEUP.md` — barge-in/interruption handling; adding a 2nd tool safely
- `section_2_rag/WRITEUP.md` — chunking/retrieval improvements for longer documents
- `section3_quantization/WRITEUP.md` — GPTQ/AWQ vs. bitsandbytes vs. GGUF
- `section_4_deployment/WRITEUP.md` — scaling to 50 concurrent users

## Assumptions, shortcuts & known limitations

- All sections use **Ollama-served `qwen2.5:3b`** as the "any LLM" of choice for consistency, except Section 3, which specifically benchmarks `Qwen2.5-1.5B-Instruct` loaded directly via `transformers`/`bitsandbytes` (not through Ollama) since that's what the quantization task requires access to raw model weights for.
- Section 3's full-precision-vs-4-bit run was executed on a free Google Colab T4 GPU rather than local hardware; the code was written/syntax-checked locally without GPU access.
- Section 2's anti-hallucination guard is two-layered: an empty-retrieval check in code (returns "No relevant context found." if the vector store returns zero chunks, before calling the LLM), plus a prompt-level instruction that also handles the case where retrieved docs list some options but don't explicitly confirm/deny what was asked. There's currently no similarity-score threshold on retrieval itself -- see `section_2_rag/README.md` for the detail and the suggested stricter version.
- Section 1 is text-mode only (LLM + tool-calling logic is real; STT/TTS are not wired to a live audio pipeline), which the assignment explicitly allows.
- Section 1.2 (bonus: swap STT/TTS provider) was not attempted.
- Section 4's Docker networking assumes Ollama runs on the host machine, not inside the container — see the Linux note above for the one extra flag that requires.
