"""Seeded, synthetic chat prompts. Word counts are not model token counts."""

import random
from dataclasses import dataclass

WORKLOADS = ("short", "long-short", "long-context", "repeated-prefix", "mixed")


@dataclass(frozen=True)
class Prompt:
    workload: str
    text: str
    max_tokens: int


def prompt_for(workload: str, seed: int, index: int) -> Prompt:
    # Each index is independent of scheduling. Use negative indices for warmups.
    rng = random.Random(f"{seed}:{index}")
    if workload == "mixed":
        workload = WORKLOADS[index % (len(WORKLOADS) - 1)]
    key = rng.randrange(1_000_000)
    question = f"Return only the record number: {key}."
    if workload == "short":
        return Prompt(workload, question, 16)
    if workload == "repeated-prefix":
        return Prompt(workload, "Sample inventory record. " * 256 + question, 32)
    if workload in ("long-short", "long-context"):
        size = 512 if workload == "long-short" else 4096
        words = rng.choices(("red", "blue", "green", "yellow"), k=size)
        suffix = question if workload == "long-short" else "Summarize these observations."
        return Prompt(workload, " ".join(words) + " " + suffix, 16 if size == 512 else 128)
    raise ValueError("unknown workload")
