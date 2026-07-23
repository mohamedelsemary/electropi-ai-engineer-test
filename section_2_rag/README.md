# Section 2 — LangChain RAG Pipeline (Task 2.1)

A Retrieval-Augmented Generation (RAG) pipeline built using **LangChain**, **ChromaDB**, and **Ollama** over QuickBite customer policy markdown files[cite: 19, 20].

---

## Document Collection & Architecture

The pipeline processes documents stored in the `data/` directory (e.g., refund policies, delivery times, FAQ).
* **Ingestion:** Text loading $\rightarrow$ Recursive Character Splitting (`chunk_size=300`, `chunk_overlap=50`) $\rightarrow$ Embedding generation via `nomic-embed-text` $\rightarrow$ Storage in ChromaDB[cite: 19].
* **Retrieval & Query:** Similarity search ($k=3$) $\rightarrow$ Context extraction & citation tracking $\rightarrow$ Strict anti-hallucination prompting $\rightarrow$ Local LLM generation via `qwen2.5:3b`.

---

## Setup & Execution

### Prerequisites
1. **Ollama** installed and running locally with the required models:
   ```bash
   ollama pull qwen2.5:3b
   ollama pull nomic-embed-text
   ollama serve
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Run

```bash
python ingest.py   # one-time: chunks data/*.md into chroma_db/
python query.py     # runs the 3 example questions and prints answers + citations
```

`query.py` also writes the 3 example questions and their actual generated answers to `example_qa_results.md` in this folder, so the results are saved to disk and not just printed to the terminal.

### Anti-hallucination guard

Two layers, both implemented in `query.py`:
1. **Empty-retrieval check (code):** `vector_store.similarity_search(question, k=3)` — if it returns zero chunks (e.g. an empty/uninitialized vector store), the pipeline returns "No relevant context found." immediately, without ever calling the LLM.
2. **Prompt-level guard (model):** the answer prompt instructs the model to use only the retrieved context, never assume or infer, and explicitly say *"I couldn't find that information in the provided documentation"* when the context doesn't answer the question -- including a rule for the case where the docs list some options but don't explicitly confirm/deny what was asked (e.g. the Bitcoin example in `example_qa_results.md`, where the FAQ lists accepted payment methods but never mentions Bitcoin, and the model correctly infers "not accepted" from that rather than hallucinating or refusing outright).

Note: retrieval currently always returns the top-3 nearest chunks regardless of how relevant they actually are (no similarity-score threshold) -- the guardrail is therefore mostly prompt-enforced rather than code-enforced. A stricter version would add a relevance-score cutoff (e.g. via `similarity_search_with_relevance_scores`) before the empty-check, so retrieval itself refuses to hand irrelevant chunks to the LLM in the first place.
