# Sandbox tiers: stronger isolation costs start-up time and money.
from dataclasses import dataclass

_ORDER = ("process", "container", "microvm")


@dataclass(frozen=True)
class SandboxTier:
    name: str
    isolation: str           # what it actually separates
    start_seconds: int
    relative_cost: float     # 1.0 = cheapest baseline, invented units


TIERS = {
    "process": SandboxTier("process", "same machine, separate process",
                           1, 1.0),
    "container": SandboxTier("container", "own filesystem and network rules",
                             8, 1.6),
    "microvm": SandboxTier("microvm", "own tiny virtual machine and kernel",
                           25, 3.2),
}


def required_tier(risk, untrusted_code=False, regulated_data=False):
    if regulated_data or (risk == "high" and untrusted_code):
        return "microvm"
    if risk in ("medium", "high") or untrusted_code:
        return "container"
    return "process"


def choose_sandbox_tier(task, worker, untrusted_code=False,
                        regulated_data=False):
    """Pick the weakest tier that is still safe — and never above the
    worker's permission ceiling. If safety needs more than the worker
    may use, reject; do not silently downgrade the isolation."""
    needed = required_tier(task.risk, untrusted_code, regulated_data)
    if _ORDER.index(needed) > _ORDER.index(worker.max_sandbox):
        raise PermissionError(
            f"task {task.task_id} needs {needed} sandbox but worker "
            f"{worker.worker_id} is capped at {worker.max_sandbox}")
    return TIERS[needed]
