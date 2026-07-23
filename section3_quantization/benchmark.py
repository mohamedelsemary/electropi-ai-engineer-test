"""
Runs Qwen2.5-1.5B-Instruct twice -- once at bf16 full precision, once
4-bit/NF4 quantized via bitsandbytes -- on the same 5 fixed prompts, and
measures memory footprint and tokens/sec for each.

Requires a CUDA GPU (bitsandbytes 4-bit quantization needs one; a free
Colab T4 is enough for a 1.5B model). Run once per mode:

    python benchmark.py --mode full
    python benchmark.py --mode quantized

Results are appended to results/results.json and the raw generations are
saved to results/<mode>_outputs.txt so outputs can be compared side by side.
"""

import argparse
import json
import os
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

from prompts import PROMPTS

MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"
MAX_NEW_TOKENS = 200
RESULTS_DIR = "results"


def load_model(mode: str):
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)

    if mode == "full":
        model = AutoModelForCausalLM.from_pretrained(
            MODEL_ID, dtype=torch.bfloat16, device_map="auto"
        )
    elif mode == "quantized":
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True,
        )
        model = AutoModelForCausalLM.from_pretrained(
            MODEL_ID, quantization_config=bnb_config, device_map="auto"
        )
    else:
        raise ValueError(f"Unknown mode: {mode}")

    return tokenizer, model


def run_prompt(tokenizer, model, prompt: str) -> tuple[str, float, int]:
    messages = [{"role": "user", "content": prompt}]
    # return_dict=True is required on recent `transformers` versions --
    # apply_chat_template now returns a BatchEncoding (input_ids +
    # attention_mask) rather than a bare tensor.
    inputs = tokenizer.apply_chat_template(
        messages,
        add_generation_prompt=True,
        return_tensors="pt",
        return_dict=True,
    ).to(model.device)
    input_len = inputs["input_ids"].shape[1]

    torch.cuda.synchronize()
    start = time.perf_counter()
    with torch.no_grad():
        output_ids = model.generate(
            **inputs,
            max_new_tokens=MAX_NEW_TOKENS,
            do_sample=False,  # deterministic, so full vs quantized is a fair comparison
        )
    torch.cuda.synchronize()
    elapsed = time.perf_counter() - start

    new_tokens = output_ids.shape[1] - input_len
    generated_text = tokenizer.decode(
        output_ids[0, input_len:], skip_special_tokens=True
    )
    return generated_text, elapsed, new_tokens


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["full", "quantized"], required=True)
    args = parser.parse_args()

    if not torch.cuda.is_available():
        raise SystemExit(
            "No CUDA GPU detected. bitsandbytes 4-bit quantization requires a GPU "
            "-- run this on a machine with one, or a free Google Colab GPU runtime."
        )

    os.makedirs(RESULTS_DIR, exist_ok=True)

    torch.cuda.reset_peak_memory_stats()
    tokenizer, model = load_model(args.mode)

    # Actual in-memory weight size, independent of peak activation memory --
    # this is the "size" half of the precision/size/speed/quality table.
    weight_bytes = sum(p.numel() * p.element_size() for p in model.parameters())
    weight_gb = weight_bytes / 1e9

    outputs = []
    total_time, total_tokens = 0.0, 0
    for i, prompt in enumerate(PROMPTS, start=1):
        text, elapsed, n_tokens = run_prompt(tokenizer, model, prompt)
        tok_per_sec = n_tokens / elapsed if elapsed > 0 else 0.0
        total_time += elapsed
        total_tokens += n_tokens
        outputs.append(
            {
                "prompt": prompt,
                "output": text,
                "seconds": round(elapsed, 3),
                "tokens_generated": n_tokens,
                "tokens_per_sec": round(tok_per_sec, 2),
            }
        )
        print(f"[{i}/{len(PROMPTS)}] {tok_per_sec:.2f} tok/s -- {prompt[:50]}...")

    peak_mem_gb = torch.cuda.max_memory_allocated() / 1e9

    summary = {
        "mode": args.mode,
        "model": MODEL_ID,
        "model_weight_size_gb": round(weight_gb, 3),
        "peak_vram_gb": round(peak_mem_gb, 3),
        "avg_tokens_per_sec": round(total_tokens / total_time, 2) if total_time else 0,
        "prompts": outputs,
    }

    # Save this run's raw text outputs for easy side-by-side reading.
    with open(f"{RESULTS_DIR}/{args.mode}_outputs.txt", "w") as f:
        for item in outputs:
            f.write(f"PROMPT: {item['prompt']}\n")
            f.write(f"OUTPUT: {item['output']}\n")
            f.write(f"({item['tokens_per_sec']} tok/s)\n{'-' * 60}\n")

    # Append/update this run's summary in the shared results.json.
    results_path = f"{RESULTS_DIR}/results.json"
    all_results = {}
    if os.path.exists(results_path):
        with open(results_path) as f:
            all_results = json.load(f)
    all_results[args.mode] = summary
    with open(results_path, "w") as f:
        json.dump(all_results, f, indent=2)

    print(f"\nModel weight size: {weight_gb:.3f} GB")
    print(f"Peak VRAM: {peak_mem_gb:.3f} GB")
    print(f"Avg tokens/sec: {summary['avg_tokens_per_sec']}")
    print(f"Saved to {results_path} and {RESULTS_DIR}/{args.mode}_outputs.txt")


if __name__ == "__main__":
    main()
