"""
Reads results/results.json (produced by two runs of benchmark.py: --mode
full and --mode quantized) and prints a markdown summary table.

Run after both benchmark.py runs are done:
    python summarize.py
"""

import json

with open("results/results.json") as f:
    results = json.load(f)

if "full" not in results or "quantized" not in results:
    raise SystemExit(
        "Need both modes run first: "
        "`python benchmark.py --mode full` and `python benchmark.py --mode quantized`."
    )

full, quant = results["full"], results["quantized"]

print("| Precision | Weight size (GB) | Peak VRAM (GB) | Avg tokens/sec |")
print("|---|---|---|---|")
print(
    f"| bf16 (full) | {full['model_weight_size_gb']} | {full['peak_vram_gb']} "
    f"| {full['avg_tokens_per_sec']} |"
)
print(
    f"| 4-bit NF4 (quantized) | {quant['model_weight_size_gb']} | "
    f"{quant['peak_vram_gb']} | {quant['avg_tokens_per_sec']} |"
)

print(
    "\nQualitative comparison: see results/full_outputs.txt and "
    "results/quantized_outputs.txt side by side for the same 5 prompts."
)
