# Task 3.1 Write-up

## GPTQ/AWQ vs. bitsandbytes vs. GGUF for production

**bitsandbytes** is what I reach for during development and experimentation
-- it quantizes on the fly at load time with a one-line config change, no
separate calibration step, so it's the fastest way to check "does this even
fit, and is quality acceptable" before committing to anything. The cost is
that it's typically the slowest of the three at inference (the on-the-fly
dequantization adds overhead per forward pass), and it's tied to the
`transformers`/PyTorch serving stack, so it's a reasonable choice for a
low-traffic internal tool or a prototype, but I wouldn't pick it as the
final production serving path if throughput matters.

**GPTQ/AWQ** are what I'd move to once the model choice is locked in and
I actually need serving throughput. Both require an offline calibration
pass on representative data before deployment, which is extra pipeline
work, but the payoff is real: the quantized weights are baked in ahead of
time (not dequantized per-request), so inference is meaningfully faster
than bitsandbytes, especially at higher batch sizes. Between the two: AWQ
tends to preserve quality slightly better at very low bit-widths (it
protects "salient" weight channels based on activation magnitude rather
than quantizing uniformly), so I'd lean AWQ when quality at 4-bit is the
binding constraint, and GPTQ when the tooling/ecosystem support for a
specific serving stack (e.g. vLLM, TGI) is the deciding factor -- both are
widely supported at this point.

**GGUF (via llama.cpp)** is the one I'd pick when the deployment target
isn't a GPU server at all -- CPU-only inference, edge devices, or
letting non-technical users run a model locally on a laptop. It's not
really competing with GPTQ/AWQ on GPU throughput; it's solving a different
problem (portability and CPU efficiency), and it comes with a huge range
of pre-quantized community checkpoints, which matters a lot when time is
tight.

**In short**, my default decision path in production is: bitsandbytes to
validate quickly -> GPTQ/AWQ once the model is fixed and I'm serving on
GPU at real traffic -> GGUF specifically when the target is CPU/edge
rather than a GPU server, regardless of traffic level.
