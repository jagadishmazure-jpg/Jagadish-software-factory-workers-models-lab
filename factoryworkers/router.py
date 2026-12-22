# Routing: permission first, hard limits second, weighted score last.
from dataclasses import dataclass

# Roles allowed to start work at all. An observer can watch, never run.
_RUN_ROLES = ("builder", "reviewer", "release_manager")
# Release work is a human-gated role, not a builder shortcut.
_KIND_ROLE = {"release": "release_manager"}


class RouteError(PermissionError):
    pass


@dataclass(frozen=True)
class RouteDecision:
    task_id: str
    model: str
    score: float
    reasons: tuple
    rejected: tuple          # (model, reason) pairs, for the audit trail


def score_model(model, task, weights=(0.5, 0.3, 0.2)):
    """Weighted score: quality rewarded, cost and latency penalised.

    Weights are a policy choice, not a law of nature. A team that
    values speed raises the latency weight; a team watching spend
    raises the cost weight. The score only ranks models that already
    passed permission and hard-limit checks.
    """
    w_quality, w_cost, w_latency = weights
    cost_part = model.cost_per_task / max(task.budget, 0.01)
    latency_part = model.latency_seconds / max(task.deadline_seconds, 1)
    return round(w_quality * model.quality
                 - w_cost * cost_part
                 - w_latency * latency_part, 4)


def _reject_reason(model, task, worker):
    if model.tier not in worker.allowed_tiers:
        return f"worker not permitted for {model.tier} tier"
    if model.quality < task.min_quality:
        return f"quality {model.quality} below minimum {task.min_quality}"
    if model.cost_per_task > task.budget:
        return f"cost {model.cost_per_task} over budget {task.budget}"
    if model.latency_seconds > task.deadline_seconds:
        return f"latency {model.latency_seconds}s over deadline"
    if model.max_context_k < task.context_k:
        return f"context {model.max_context_k}k too small for {task.context_k}k"
    return ""


def route_task(task, worker, models, weights=(0.5, 0.3, 0.2)):
    """Pick a model for a task, or reject loudly with every reason."""
    if worker.role not in _RUN_ROLES:
        raise RouteError(f"role {worker.role} may not start factory work")
    needed = _KIND_ROLE.get(task.kind)
    if needed and worker.role != needed:
        raise RouteError(f"{task.kind} work needs role {needed}, "
                         f"not {worker.role}")
    if not models:
        raise RouteError("no models configured")
    rejected, eligible = [], []
    for model in models:
        reason = _reject_reason(model, task, worker)
        if reason:
            rejected.append((model.name, reason))
        else:
            eligible.append(model)
    if not eligible:
        detail = "; ".join(f"{name}: {why}" for name, why in rejected)
        raise RouteError(f"no eligible model for {task.task_id} ({detail})")
    best = max(eligible, key=lambda m: score_model(m, task, weights))
    return RouteDecision(
        task_id=task.task_id, model=best.name,
        score=score_model(best, task, weights),
        reasons=(f"quality={best.quality}", f"cost={best.cost_per_task}",
                 f"latency={best.latency_seconds}s"),
        rejected=tuple(rejected))
