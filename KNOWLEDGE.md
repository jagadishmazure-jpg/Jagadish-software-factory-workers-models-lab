# Knowledge notes — workers, models and factory shape

By Aventure Cloud. Fictional scenario, offline code, original notes.

## The one idea
A factory is a set of choices: how many factories, which workers may
do what, which model each task deserves, and how strong each sandbox
must be. Every choice trades cost, latency (waiting time) and quality
against each other. Good engineering makes the trade-off explicit,
checks permission before preference, and writes the reasons down.

## Words in simple English
- **Worker** — the role that starts or supervises a run: builder,
  reviewer, release manager, observer. Roles carry permissions.
- **Model profile** — a model described by quality, cost, latency and
  context size, instead of by brand name.
- **Routing** — choosing which model gets which task.
- **Topology** — the shape of the whole system: one factory, one per
  domain, or one per team.
- **Sandbox tier** — how strong the isolation box is: process,
  container, or micro-VM. Stronger is slower to start and costs more.
- **Blast radius** — how much breaks when one thing breaks.

## Rules this lab enforces in code
1. Permission first: role and model tier are checked before scoring.
2. Hard limits second: minimum quality, budget, deadline, context size.
3. Weighted score last: quality rewarded, cost and latency penalised;
   the weights are a stated policy, and changing them changes winners.
4. Rejected models keep their rejection reasons for the audit trail.
5. One factory is the default; split only for regulated separation or
   many teams at high volume, and record the watch-outs.
6. Sandbox isolation is never downgraded to fit a permission ceiling.
7. A routing-policy change ships only after labelled evaluations pass,
   no permission violations occurred, and a human approved.

## Java comparison
Routing is like a strategy pattern with a guard clause: permission and
limits are the guard, the weighted score is the strategy. Topology is
the old monolith-versus-services question, answered with queues and
blast radius instead of fashion.
