# Software Factory workers/models lab. Fictional, offline, standard library only.
"""One factory vs many, worker and model routing, sandbox trade-offs."""
from .models import ModelProfile, TaskRequest, Worker
from .router import RouteError, route_task, score_model
from .topology import TopologyDecision, choose_topology
from .sandbox_tiers import SandboxTier, choose_sandbox_tier
from .capacity import CapacityError, estimate_queue
from .gate import GateDecision, evaluate_gate

__all__ = [
    "ModelProfile", "TaskRequest", "Worker", "RouteError", "route_task",
    "score_model", "TopologyDecision", "choose_topology", "SandboxTier",
    "choose_sandbox_tier", "CapacityError", "estimate_queue",
    "GateDecision", "evaluate_gate",
]
