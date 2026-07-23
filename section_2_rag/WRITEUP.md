# Section 2 — LangChain RAG Write-Up

## 1. Architectural Decisions & Anti-Hallucination
* **Pipeline Design:** Built using LangChain (`langchain-chroma`, `langchain-ollama`, `langchain-text-splitters`)[cite: 22]. Documents are loaded from `data/` and split using `RecursiveCharacterTextSplitter` (`chunk_size=300`, `chunk_overlap=50`) to preserve complete policy rules and context flow[cite: 19, 22].
* **Embeddings & Storage:** Uses `nomic-embed-text` via Ollama for dense vector generation, persisted locally in ChromaDB[cite: 19, 22]. Answers are generated via `qwen2.5:3b`[cite: 20, 22].
* **Anti-Hallucination Guardrails:**
  * **Strict Context Prompting:** The system prompt strictly limits the LLM to retrieved context chunks[cite: 20, 22]. If context is missing, it explicitly outputs: `"No relevant context found."`[cite: 20, 22].
  * **Hyperparameter Controls:** Configured with near-deterministic parameters (`temperature=0.02`, `top_k=10`, `top_p=0.70`) to suppress creative sampling and guarantee responses remain strictly grounded in retrieved facts.
* **Source Citations:** Every chunk attaches its source filename (`metadata["source"]`)[cite: 19, 22]. These citations are parsed and output alongside answers for full verification[cite: 20].

---

## 2. Scaling Retrieval for Large Enterprise Documents
If answer quality degrades on larger, complex, or multi-page document collections, I would enhance the retrieval pipeline as follows:

1. **Parent-Document Chunking:** Move to hierarchical chunking—embedding small child chunks (100–200 tokens) for precise vector matching while passing larger parent sections (500–1000 tokens) to the LLM to preserve structural context.
2. **Hybrid Search (BM25 + Dense Vectors):** Combine dense semantic embeddings (ChromaDB) with sparse keyword search (BM25). Dense search captures context meaning, while sparse search guarantees exact keyword matching for specific product IDs, policy numbers, or jargon.
3. **Two-Stage Re-Ranking Pipeline:** Retrieve an initial broad context set ($k=20$) via fast hybrid search, then refine them through a Cross-Encoder Re-ranker (e.g., `bge-reranker` or Cohere) to isolate the top 3 most relevant chunks for the LLM prompt.