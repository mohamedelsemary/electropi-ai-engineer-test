# Task 4.1 Write-up: Scaling to 50 Concurrent Users

Serving a single Ollama model behind a basic FastAPI proxy will bottleneck under high traffic because requests queue sequentially[cite: 17]. To reliably support 50 concurrent users in production, I would apply the following architecture upgrades[cite: 17]:

1. **Continuous Batching via vLLM / TGI:**
   * Transition from Ollama to a high-throughput engine like vLLM or TGI[cite: 17]. Continuous batching merges iteration-level requests into unified GPU execution steps, multiplying throughput by 5-10x without extra hardware[cite: 17].
2. **Asynchronous Request Queueing:**
   * Implement a Redis-backed queue (or bounded `asyncio.Semaphore`) with explicit request timeout limits[cite: 17]. This prevents cascade timeouts and yields graceful degradation ("Service Busy") rather than server crashes under sudden traffic spikes[cite: 17].
3. **Horizontal Autoscaling:**
   * Deploy multiple API and engine container instances behind a Load Balancer (e.g., NGINX / Traefik)[cite: 17]. Autoscale instances based on GPU Memory/Queue Depth rather than CPU utilization[cite: 17].
4. **Targeted Caching:**
   * Cache common query embeddings and static FAQ completions (using Redis) to bypass model execution entirely for repeated patterns[cite: 17].