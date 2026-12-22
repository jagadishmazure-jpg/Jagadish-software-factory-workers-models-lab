# Capacity: how long the queue waits, given workers and task size.
import math


class CapacityError(ValueError):
    pass


def estimate_queue(tasks, workers, minutes_per_task, max_parallel_per_worker=2):
    """Simple queue maths a team can argue with.

    Slots = workers x parallel runs each. Waves = ceil(tasks / slots).
    The honest output is a wait estimate plus utilisation, so a team
    can decide: add workers, split tasks smaller, or accept the wait.
    """
    if tasks < 0 or workers < 1 or minutes_per_task <= 0:
        raise CapacityError("tasks/workers/minutes must be sensible")
    if max_parallel_per_worker < 1:
        raise CapacityError("max_parallel_per_worker must be at least 1")
    slots = workers * max_parallel_per_worker
    waves = math.ceil(tasks / slots) if tasks else 0
    return {
        "slots": slots,
        "waves": waves,
        "wait_minutes": waves * minutes_per_task,
        "utilisation": round(tasks / (slots * waves), 2) if waves else 0.0,
        "advice": ("add workers or split tasks" if waves >= 4
                   else "capacity looks healthy"),
    }
