import pytest
from factoryworkers.capacity import CapacityError, estimate_queue
from factoryworkers.gate import evaluate_gate
from factoryworkers.models import TaskRequest, Worker
from factoryworkers.sandbox_tiers import choose_sandbox_tier, required_tier
from factoryworkers.scenario import BUILDER, CODE_TASK, DOCS_TASK, HARD_TASK
from factoryworkers.topology import choose_topology


def test_small_org_gets_one_factory():
    decision = choose_topology(teams=2, tasks_per_day=30)
    assert decision.shape == "one_factory"


def test_regulated_domains_split_by_domain():
    assert choose_topology(teams=3, regulated_domains=2).shape == "one_per_domain"
    assert choose_topology(teams=1, strict_data_separation=True).shape == \
        "one_per_domain"


def test_many_teams_high_volume_split_by_team():
    decision = choose_topology(teams=8, tasks_per_day=400)
    assert decision.shape == "one_per_team"
    assert any("drift" in w for w in decision.watch_outs)


def test_one_regulated_domain_stays_fenced_inside():
    decision = choose_topology(teams=2, regulated_domains=1)
    assert decision.shape == "one_factory"
    assert any("fence" in w for w in decision.watch_outs)


def test_topology_inputs_validated():
    with pytest.raises(ValueError):
        choose_topology(teams=0)


@pytest.mark.parametrize("risk,untrusted,regulated,expected", [
    ("low", False, False, "process"),
    ("medium", False, False, "container"),
    ("low", True, False, "container"),
    ("high", True, False, "microvm"),
    ("low", False, True, "microvm"),
])
def test_required_tier_matrix(risk, untrusted, regulated, expected):
    assert required_tier(risk, untrusted, regulated) == expected


def test_tier_choice_respects_worker_ceiling():
    assert choose_sandbox_tier(DOCS_TASK, BUILDER).name == "process"
    assert choose_sandbox_tier(CODE_TASK, BUILDER).name == "container"
    with pytest.raises(PermissionError):
        # High-risk untrusted code needs microvm; builder caps at container.
        choose_sandbox_tier(HARD_TASK, BUILDER, untrusted_code=True)


def test_stronger_tier_costs_more_and_starts_slower():
    low = choose_sandbox_tier(DOCS_TASK, BUILDER)
    high = choose_sandbox_tier(HARD_TASK, Worker(
        "w-x", "builder", max_sandbox="microvm"), untrusted_code=True)
    assert high.relative_cost > low.relative_cost
    assert high.start_seconds > low.start_seconds


def test_capacity_estimate():
    est = estimate_queue(tasks=40, workers=5, minutes_per_task=30,
                         max_parallel_per_worker=2)
    assert est["slots"] == 10 and est["waves"] == 4
    assert est["wait_minutes"] == 120
    assert "add workers" in est["advice"]


def test_capacity_healthy_and_empty():
    assert estimate_queue(5, 5, 30)["advice"] == "capacity looks healthy"
    assert estimate_queue(0, 5, 30)["wait_minutes"] == 0
    with pytest.raises(CapacityError):
        estimate_queue(5, 0, 30)


def test_gate_allows_evaluated_approved_policy():
    assert evaluate_gate(0.92, approved_by="Priya Nair").allowed


@pytest.mark.parametrize("kwargs", [
    {"pass_rate": 0.70, "approved_by": "Priya Nair"},
    {"pass_rate": 0.95},
    {"pass_rate": 0.95, "approved_by": "Priya Nair", "bypass_requested": True},
    {"pass_rate": 0.95, "approved_by": "Priya Nair", "permission_violations": 1},
])
def test_gate_rejects_unsafe_policy_changes(kwargs):
    assert not evaluate_gate(**kwargs).allowed
