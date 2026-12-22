# One factory or several? Decide from isolation needs, not fashion.
from dataclasses import dataclass


@dataclass(frozen=True)
class TopologyDecision:
    shape: str               # one_factory | one_per_domain | one_per_team
    reasons: tuple
    watch_outs: tuple


def choose_topology(teams=1, regulated_domains=0, shared_platform_team=True,
                    tasks_per_day=20, strict_data_separation=False):
    """Return a factory shape with the reasons spelled out.

    One factory is the default: one queue, one policy set, one place
    to observe. Split only when a real force pushes: regulated data
    that must not mix, many teams contending for one queue, or no
    shared platform team to run the common factory.
    """
    if teams < 1 or tasks_per_day < 0 or regulated_domains < 0:
        raise ValueError("teams/tasks/domains must be sensible")
    reasons, watch = [], []
    if strict_data_separation or regulated_domains >= 2:
        reasons.append("regulated domains must not share queues, "
                       "sandboxes or audit trails")
        watch.append("each factory needs its own policy and on-call")
        return TopologyDecision("one_per_domain", tuple(reasons), tuple(watch))
    if teams >= 6 and tasks_per_day >= 200:
        reasons.append("many teams and high volume: one queue becomes "
                       "the bottleneck and the blast radius")
        watch.append("keep one shared policy library or factories drift apart")
        return TopologyDecision("one_per_team", tuple(reasons), tuple(watch))
    reasons.append("one queue, one policy set, one observability story")
    if not shared_platform_team:
        watch.append("name an owner for the shared factory, or it rots")
    if regulated_domains == 1:
        watch.append("fence the regulated domain with its own sandbox "
                     "tier, keys and audit stream inside the one factory")
    watch.append("revisit when teams or volume grow past the thresholds")
    return TopologyDecision("one_factory", tuple(reasons), tuple(watch))
