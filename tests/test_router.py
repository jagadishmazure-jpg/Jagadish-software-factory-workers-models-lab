import pytest
from factoryworkers.models import TaskRequest, Worker
from factoryworkers.router import RouteError, route_task, score_model
from factoryworkers.scenario import (BUILDER, CODE_TASK, DOCS_TASK,
                                     HARD_TASK, MODELS, OBSERVER, RELEASE,
                                     SENIOR)


def test_docs_task_routes_to_cheap_fast_model():
    decision = route_task(DOCS_TASK, BUILDER, MODELS)
    assert decision.model == "swift-small"


def test_code_task_routes_to_mid_model():
    decision = route_task(CODE_TASK, BUILDER, MODELS)
    assert decision.model == "steady-mid"
    rejected = dict(decision.rejected)
    assert "quality" in rejected["swift-small"]
    assert "not permitted" in rejected["deep-large"]


def test_hard_task_needs_permitted_senior():
    assert route_task(HARD_TASK, SENIOR, MODELS).model == "deep-large"
    with pytest.raises(RouteError):
        route_task(HARD_TASK, BUILDER, MODELS)   # restricted tier denied


def test_observer_cannot_start_work():
    with pytest.raises(RouteError):
        route_task(DOCS_TASK, OBSERVER, MODELS)


def test_release_work_needs_release_manager():
    task = TaskRequest("NH-504", "release", min_quality=0.65, budget=2.0)
    with pytest.raises(RouteError):
        route_task(task, BUILDER, MODELS)
    assert route_task(task, RELEASE, MODELS).model


def test_budget_deadline_context_are_hard_limits():
    tight_budget = TaskRequest("T", "code", min_quality=0.8, budget=0.5)
    with pytest.raises(RouteError):
        route_task(tight_budget, SENIOR, MODELS)
    tight_deadline = TaskRequest("T", "code", min_quality=0.8, budget=9.0,
                                 deadline_seconds=30)
    with pytest.raises(RouteError):
        route_task(tight_deadline, SENIOR, MODELS)
    huge_context = TaskRequest("T", "code", min_quality=0.8, budget=9.0,
                               deadline_seconds=900, context_k=512)
    with pytest.raises(RouteError):
        route_task(huge_context, SENIOR, MODELS)


def test_no_models_configured_rejected():
    with pytest.raises(RouteError):
        route_task(DOCS_TASK, BUILDER, ())


def test_weights_change_the_winner():
    task = TaskRequest("T", "code", min_quality=0.7, budget=6.0,
                       deadline_seconds=900, context_k=32)
    quality_first = route_task(task, SENIOR, MODELS, weights=(0.9, 0.05, 0.05))
    cost_first = route_task(task, SENIOR, MODELS, weights=(0.2, 0.7, 0.1))
    assert quality_first.model == "deep-large"
    assert cost_first.model == "swift-small"


def test_score_rewards_quality_penalises_cost():
    cheap, deep = MODELS[0], MODELS[2]
    task = TaskRequest("T", "code", budget=6.0, deadline_seconds=900)
    assert score_model(deep, task, weights=(1.0, 0.0, 0.0)) > \
        score_model(cheap, task, weights=(1.0, 0.0, 0.0))
    assert score_model(cheap, task, weights=(0.0, 1.0, 0.0)) > \
        score_model(deep, task, weights=(0.0, 1.0, 0.0))


def test_bad_model_and_task_values_rejected():
    with pytest.raises(ValueError):
        TaskRequest("T", "code", risk="extreme")
    with pytest.raises(ValueError):
        TaskRequest("T", "code", min_quality=1.5)
