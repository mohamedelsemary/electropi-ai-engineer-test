"""Fixed prompts used to compare full-precision vs quantized output.

Kept short and varied on purpose: one factual, one reasoning, one code,
one instruction-following, one open-ended -- so quality differences (if
any) show up across different task types rather than just one.
"""

PROMPTS = [
    "What is the capital of Egypt, and what is it known for?",
    "If a train travels 60 km in 45 minutes, what is its average speed in km/h? Show your reasoning.",
    "Write a Python function that returns the nth Fibonacci number using recursion.",
    "Summarize the following in exactly two sentences: 'Quantization reduces the numerical "
    "precision used to store a model's weights, trading some accuracy for lower memory usage "
    "and faster inference, which matters a lot when deploying large language models on "
    "limited hardware.'",
    "Give three tips for someone learning to cook rice for the first time.",
]
