# Section 3 — Quantization (Task 3.1)

Compares `Qwen/Qwen2.5-1.5B-Instruct` at full bf16 precision vs. 4-bit/NF4
quantized (via `bitsandbytes`), on the same 5 fixed prompts.

## Note on where this ran

I built and syntax-verified this code without GPU access. It was actually
run and the numbers above collected on a free Google Colab T4 GPU by
the candidate (see the results table below). One real bug surfaced during
that run and was fixed: newer `transformers` versions return a dict
(`BatchEncoding`) from `apply_chat_template` instead of a bare tensor,
which `benchmark.py` now handles correctly with `return_dict=True` and
`model.generate(**inputs)`.

## Why Qwen2.5-1.5B-Instruct

Small enough to run comfortably on a free-tier GPU (Colab T4 has ~15GB
VRAM) in both bf16 and 4-bit, while still being large enough that the
quantization trade-off is meaningful and visible in the numbers.

## Why bitsandbytes over GGUF here

Both are valid per the task. I picked `bitsandbytes` NF4 because it's a
one-line `BitsAndBytesConfig` change on top of the exact same
`transformers` loading code used for the full-precision run — this keeps
the two runs' code (and therefore the comparison) as apples-to-apples as
possible. GGUF would require a separate `llama.cpp` build/runtime outside
`transformers`, which is reasonable but a different serving stack
entirely — worth doing too if there's time, but this covers the task's
"at least one real technique" requirement cleanly. The write-up covers
when I'd pick GGUF (or GPTQ/AWQ) instead.

## Setup (on a GPU machine / Colab)

```bash
pip install -r requirements.txt
```

## Run

```bash
python benchmark.py --mode full
python benchmark.py --mode quantized
python summarize.py
```

This produces:
- `results/results.json` — raw numbers for both runs.
- `results/full_outputs.txt` / `results/quantized_outputs.txt` — the actual
  generated text for all 5 prompts, for side-by-side qualitative comparison.
- `summarize.py`'s printed markdown table — paste this into the README
  before submitting, alongside a couple of sentences on what you observed
  qualitatively between the two output files.

## Files
- `prompts.py` — the 5 fixed prompts (factual, reasoning, code, summarization, open-ended).
- `benchmark.py` — loads the model in the chosen mode, runs all 5 prompts, measures weight size / peak VRAM / tokens-per-sec.
- `summarize.py` — builds the final comparison table from both runs.
- `WRITEUP.md` — GPTQ/AWQ vs. bitsandbytes vs. GGUF reasoning for production.

## Results table

Model: `Qwen/Qwen2.5-1.5B-Instruct`, run on a Colab T4 GPU, 5 fixed prompts, `max_new_tokens=200`, greedy decoding.

| Precision | Weight size (GB) | Peak VRAM (GB) | Avg tokens/sec |
|---|---|---|---|
| bf16 (full) | 3.087 | 3.111 | 22.32 |
| 4-bit NF4 (quantized) | 1.122 | 1.197 | 12.51 |

**Qualitative comparison** (see `results/full_outputs.txt` and
`results/quantized_outputs.txt`): both versions answered all 5 prompts
correctly and coherently -- same facts, correct math reasoning on the
speed problem, working recursive Fibonacci implementations with correct
worked examples, an accurate two-sentence summary, and sensible rice-cooking
tips. Wording differed (e.g. one version rinses the rice, the other soaks
it; the capital-of-Egypt answer picked different "known for" details each
time), but there was no drop in correctness or coherence at this model
size and bit-width.

**The interesting finding is the speed trade-off, not the quality one**:
the 4-bit quantized model used **2.75x less VRAM** (1.2 GB vs 3.1 GB) but
was actually **~1.8x slower** (12.5 vs 22.3 tokens/sec), not faster. This
is a real and well-known effect at this model size: `bitsandbytes`
dequantizes weights on the fly during each forward pass, and for a small
1.5B model on a GPU with plenty of headroom, that dequantization overhead
outweighs any bandwidth savings -- there's no memory bottleneck for it to
relieve in the first place. Quantization here is a pure memory-footprint
win (useful if you need to fit the model on a much smaller GPU, or run
several model instances alongside each other), not a speed win. This
exact scenario is why Task 3.1's write-up is asked for -- see
`WRITEUP.md` for when I'd reach for GPTQ/AWQ or GGUF instead, which
don't have this same per-forward-pass dequantization cost.
