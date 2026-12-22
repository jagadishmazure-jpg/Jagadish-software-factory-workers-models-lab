#!/usr/bin/env python3
"""Offline demo. Fictional NorthHarvest Foods; invented model profiles."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from factoryworkers.capacity import estimate_queue
from factoryworkers.gate import evaluate_gate
from factoryworkers.router import RouteError, route_task
from factoryworkers.sandbox_tiers import choose_sandbox_tier
from factoryworkers.scenario import (BUILDER, CODE_TASK, DOCS_TASK,
                                     HARD_TASK, MODELS, OBSERVER, SENIOR)
from factoryworkers.topology import choose_topology


def main():
    shape = choose_topology(teams=3, regulated_domains=1, tasks_per_day=60)
    print(f"01 Topology: shape={shape.shape} reasons={len(shape.reasons)} "
          f"watch_outs={len(shape.watch_outs)}")

    for task, worker in ((DOCS_TASK, BUILDER), (CODE_TASK, BUILDER),
                         (HARD_TASK, SENIOR)):
        d = route_task(task, worker, MODELS)
        print(f"02 Route: task={d.task_id} model={d.model} score={d.score} "
              f"rejected={len(d.rejected)}")

    try:
        route_task(HARD_TASK, BUILDER, MODELS)
        denied = "allowed"
    except RouteError:
        denied = "rejected"
    try:
        route_task(DOCS_TASK, OBSERVER, MODELS)
        observer = "allowed"
    except RouteError:
        observer = "rejected"
    print(f"03 Permission: restricted_model_for_builder={denied} "
          f"observer_starts_work={observer}")

    tier = choose_sandbox_tier(CODE_TASK, BUILDER)
    print(f"04 Sandbox: task={CODE_TASK.task_id} tier={tier.name} "
          f"start={tier.start_seconds}s relative_cost={tier.relative_cost}")

    est = estimate_queue(tasks=40, workers=5, minutes_per_task=30)
    print(f"05 Capacity: slots={est['slots']} waves={est['waves']} "
          f"wait={est['wait_minutes']}m advice={est['advice']}")

    gate = evaluate_gate(0.92, approved_by="Priya Nair")
    bypass = evaluate_gate(0.92, approved_by="Priya Nair",
                           bypass_requested=True)
    print(f"06 Policy gate: allowed={gate.allowed} "
          f"bypass_allowed={bypass.allowed}")
    print("Final safe state: factory=one_factory routing=permission-first "
          "safe=True")


if __name__ == "__main__":
    main()
