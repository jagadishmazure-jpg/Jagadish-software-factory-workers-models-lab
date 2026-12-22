# Fictional scenario: NorthHarvest Foods (invented). Model names are
# invented profiles, not real products; numbers are teaching values.
from .models import ModelProfile, TaskRequest, Worker

MODELS = (
    ModelProfile("swift-small", quality=0.72, cost_per_task=0.20,
                 latency_seconds=60, max_context_k=64),
    ModelProfile("steady-mid", quality=0.86, cost_per_task=1.10,
                 latency_seconds=240, max_context_k=128),
    ModelProfile("deep-large", quality=0.94, cost_per_task=4.50,
                 latency_seconds=600, max_context_k=256,
                 tier="restricted"),
)

BUILDER = Worker("w-asha", "builder", allowed_tiers=("standard",),
                 max_sandbox="container", daily_budget=50.0)
SENIOR = Worker("w-mateo", "builder",
                allowed_tiers=("standard", "restricted"),
                max_sandbox="microvm", daily_budget=200.0)
OBSERVER = Worker("w-rin", "observer")
RELEASE = Worker("w-priya", "release_manager",
                 allowed_tiers=("standard", "restricted"),
                 max_sandbox="microvm")

DOCS_TASK = TaskRequest("NH-501", "docs", min_quality=0.65, budget=1.0,
                        deadline_seconds=300, context_k=16)
CODE_TASK = TaskRequest("NH-502", "code", min_quality=0.82, budget=2.0,
                        deadline_seconds=600, context_k=64, risk="medium")
HARD_TASK = TaskRequest("NH-503", "code", min_quality=0.92, budget=6.0,
                        deadline_seconds=900, context_k=200, risk="high")
