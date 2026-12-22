# Jagadish-software-factory-workers-models-lab

**Recruiter summary.** The trade-off engine of a software factory:
one factory or several, which worker role may start which work, which
model each task deserves, and how strong each sandbox must be.
Routing is permission-first — role and restricted-tier checks run
before any scoring — then hard limits (minimum quality, budget,
deadline, context size), then a weighted cost-latency-quality score
whose weights are stated policy. Rejected models keep their reasons
for audit. Sandbox isolation is never silently downgraded to fit a
worker's permission ceiling; the task is rejected instead. One
fictional scenario runs end to end: NorthHarvest Foods (invented)
keeps one factory with a fenced regulated domain, routes a docs task
to a cheap fast model profile, a code task to a mid profile, and a
hard task to a restricted profile only for a permitted senior worker,
while a builder requesting the restricted tier and an observer trying
to start work are both rejected. **29 tests, all passing locally;
standard library only, no live model, cloud account or network, no
keys.** Model profiles and numbers are invented teaching values.

## Demo

```text
01 Topology: shape=one_factory reasons=1 watch_outs=2
02 Route: task=NH-501 model=swift-small score=0.26 rejected=2
02 Route: task=NH-502 model=steady-mid score=0.185 rejected=2
02 Route: task=NH-503 model=deep-large score=0.1117 rejected=2
03 Permission: restricted_model_for_builder=rejected observer_starts_work=rejected
04 Sandbox: task=NH-502 tier=container start=8s relative_cost=1.6
05 Capacity: slots=10 waves=4 wait=120m advice=add workers or split tasks
06 Policy gate: allowed=True bypass_allowed=False
Final safe state: factory=one_factory routing=permission-first safe=True
```

Run it: `python3 scripts/demo.py` · Verify: `python3 scripts/verify.py`
· Tests: `python3 -m pytest -q` (29 tests)

## What each module teaches

| Module | Idea |
| --- | --- |
| `factoryworkers/router.py` | Permission → hard limits → weighted cost-latency-quality score; rejection reasons kept |
| `factoryworkers/topology.py` | One factory vs one per domain vs one per team, with reasons and watch-outs |
| `factoryworkers/sandbox_tiers.py` | Process / container / micro-VM tiers; weakest safe tier; never downgrade isolation |
| `factoryworkers/capacity.py` | Slots, waves, wait estimate and utilisation from workers and task size |
| `factoryworkers/gate.py` | Policy-change gate: evaluation pass rate, no permission violations, human approval |
| `factoryworkers/scenario.py` | Fictional NorthHarvest workers, tasks and invented model profiles |

## Honest limits

This is an offline learning lab. Model profiles, costs, latencies and
quality numbers are invented to teach the trade-off, not measurements
of any real model. Nothing here contacts a real system, provisions
cloud resources, or proves production behaviour. Deployment shape is
shown, not run, in `written_not_run/`.

By Aventure Cloud.
