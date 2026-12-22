# Fictional offline models. Costs/latency/quality are invented teaching numbers.
from dataclasses import dataclass


@dataclass(frozen=True)
class ModelProfile:
    """One model option described by its trade-offs, not its brand."""
    name: str
    quality: float          # 0..1 expected task success quality
    cost_per_task: float    # invented currency units per task
    latency_seconds: int    # typical wall-clock per task
    max_context_k: int      # context window, thousands of tokens
    tier: str = "standard"  # standard | restricted (needs permission)

    def __post_init__(self):
        if not 0 <= self.quality <= 1:
            raise ValueError("quality must be between 0 and 1")
        if self.cost_per_task < 0 or self.latency_seconds <= 0:
            raise ValueError("cost/latency must be sensible")
        if self.tier not in ("standard", "restricted"):
            raise ValueError("tier must be standard or restricted")


@dataclass(frozen=True)
class Worker:
    """A factory worker: a role, its permissions, its sandbox ceiling."""
    worker_id: str
    role: str               # builder | reviewer | release_manager | observer
    allowed_tiers: tuple = ("standard",)
    max_sandbox: str = "container"   # process | container | microvm
    daily_budget: float = 50.0


@dataclass(frozen=True)
class TaskRequest:
    task_id: str
    kind: str               # code | review | docs | research | release
    min_quality: float = 0.7
    budget: float = 5.0
    deadline_seconds: int = 900
    context_k: int = 32
    risk: str = "low"       # low | medium | high

    def __post_init__(self):
        if self.risk not in ("low", "medium", "high"):
            raise ValueError("risk must be low, medium or high")
        if not 0 <= self.min_quality <= 1:
            raise ValueError("min_quality must be between 0 and 1")
