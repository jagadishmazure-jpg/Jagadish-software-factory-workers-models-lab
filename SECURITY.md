# Security notes

- Offline by design: no network calls, no keys, no real models or data.
- All companies, people, workers and model profiles are fictional;
  cost, latency and quality numbers are invented teaching values.
- Routing checks permission before score: a worker who may not use a
  restricted model tier never receives it, however good its score.
- Sandbox isolation is never silently downgraded to fit a worker's
  permission ceiling; the task is rejected instead.
- The policy gate has no bypass path; requesting one is a rejection.
