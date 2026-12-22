# Promotion gate for routing/policy changes: evaluate before trusting.
from dataclasses import dataclass


@dataclass(frozen=True)
class GateDecision:
    allowed: bool
    reasons: tuple = ()


def evaluate_gate(pass_rate, threshold=0.85, approved_by="",
                  bypass_requested=False, permission_violations=0):
    """A new routing policy ships only if labelled evaluations pass,
    a human approves, and no permission rule was violated in trials.
    A bypass request is itself a rejection."""
    reasons = []
    if bypass_requested:
        reasons.append("bypass requested; gate has no bypass path")
    if pass_rate < threshold:
        reasons.append(f"evaluation pass rate {pass_rate} below {threshold}")
    if permission_violations:
        reasons.append(f"{permission_violations} permission violations in trials")
    if not approved_by:
        reasons.append("human approval missing")
    return GateDecision(allowed=not reasons, reasons=tuple(reasons))
