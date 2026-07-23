# Section 1 — LiveKit Voice Agent (Task 1.1)

A clean-architecture, real-time voice customer support agent built for **QuickBite** (a food delivery app) using the **LiveKit Agents SDK**. 

The system leverages local LLM inference via **Ollama (`qwen2.5:3b`)** exposed through LiveKit's OpenAI-compatible interface, implementing full tool-calling capabilities with safeguards.

---

## System Overview & Architecture

* **LLM Engine:** Local `qwen2.5:3b` via Ollama (`openai.LLM.with_ollama`).
* **System Persona:** A friendly, concise support agent for **QuickBite**[cite: 15].
* **Tools Implemented (`@function_tool`):**
  1. `get_order_status(order_id)`: Looks up order details and ETA[cite: 13, 16].
  2. `cancel_order(order_id)`: Safely cancels pending orders with confirmation[cite: 13, 16].
* **Safety Protocols:** The prompt enforces strict confirmation routines before executing high-impact actions like order cancellation[cite: 15, 16].

---

## 🛠️ Requirements & Setup

### Prerequisites
1. **Python 3.10+**
2. **Ollama** installed and running locally with the `qwen2.5:3b` model:
   ```bash
   ollama pull qwen2.5:3b
   ollama serve
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Run

Run this **from the parent directory that contains `section_1_livekit/`** (not from inside it), as a module:

```bash
python -m section_1_livekit.main
```

This starts a text-mode chat loop. Type a message like:

```
👤 [You]: What's the status of order A1002?
```

and the agent will call `get_order_status` behind the scenes — you'll see it logged live as:

```
⚙️  [System Notice]: LLM decided to call tool 'get_order_status' with args: {'order_id': 'A1002'}
⚙️  [System Notice]: Tool execution finished. Result: Order A1002 is currently 'preparing', with about 25 minute(s) remaining.
```

Try `cancel order A1002` to see the confirmation-before-action safeguard, and `exit` or `quit` to end the session.

### Evidence of tool-calling

A saved transcript of a real session (showing both tools being invoked) is in `transcript.log` in this folder.
