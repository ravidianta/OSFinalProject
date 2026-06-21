def fcfs(processes):
    processes = sorted(processes, key=lambda p: p["arrival"])
    current_time = 0
    gantt = []

    for p in processes:
        if current_time < p["arrival"]:
            current_time = p["arrival"]

        start = current_time
        p["completion"] = current_time + p["burst"]
        current_time = p["completion"]

        gantt.append((p["pid"], start, current_time))

    return processes, gantt


def sjf(processes):
    current_time = 0
    finished = []
    remaining = processes[:]
    gantt = []

    while remaining:
        available = [p for p in remaining if p["arrival"] <= current_time]
        if not available:
            current_time = min(p["arrival"] for p in remaining)
            continue

        next_process = min(available, key=lambda p: p["burst"])
        start = current_time
        next_process["completion"] = current_time + next_process["burst"]
        current_time = next_process["completion"]

        gantt.append((next_process["pid"], start, current_time))

        remaining.remove(next_process)
        finished.append(next_process)

    return finished, gantt


def priority_scheduling(processes):
    current_time = 0
    finished = []
    remaining = processes[:]
    gantt = []

    while remaining:
        available = [p for p in remaining if p["arrival"] <= current_time]
        if not available:
            current_time = min(p["arrival"] for p in remaining)
            continue

        next_process = min(available, key=lambda p: p["priority"])
        start = current_time
        next_process["completion"] = current_time + next_process["burst"]
        current_time = next_process["completion"]

        gantt.append((next_process["pid"], start, current_time))

        remaining.remove(next_process)
        finished.append(next_process)

    return finished, gantt


def round_robin(processes, quantum=2):
    processes = sorted(processes, key=lambda p: p["arrival"])
    for p in processes:
        p["remaining"] = p["burst"]

    current_time = 0
    queue = []
    finished = []
    gantt = []
    i = 0

    def enqueue_arrivals():
        nonlocal i
        while i < len(processes) and processes[i]["arrival"] <= current_time:
            queue.append(processes[i])
            i += 1

    enqueue_arrivals()
    if not queue and processes:
        current_time = processes[0]["arrival"]
        enqueue_arrivals()

    while queue:
        p = queue.pop(0)

        run_time = min(quantum, p["remaining"])
        start = current_time
        current_time += run_time
        p["remaining"] -= run_time

        gantt.append((p["pid"], start, current_time))

        enqueue_arrivals()

        if p["remaining"] > 0:
            queue.append(p)
        else:
            p["completion"] = current_time
            finished.append(p)

    return finished, gantt


def add_times(processes):
    for p in processes:
        p["turnaround"] = p["completion"] - p["arrival"]
        p["waiting"] = p["turnaround"] - p["burst"]
    return processes

def srtf(processes):
    processes = [dict(p) for p in processes]
    for p in processes:
        p["remaining"] = p["burst"]

    current_time = 0
    finished = []
    gantt = []
    last_pid = None
    segment_start = None

    total_burst = sum(p["burst"] for p in processes)
    max_arrival = max(p["arrival"] for p in processes)
    time_limit = total_burst + max_arrival + 1

    while len(finished) < len(processes) and current_time <= time_limit:
        # who has arrived and isn't done yet?
        available = [p for p in processes if p["arrival"] <= current_time and p["remaining"] > 0]

        if not available:
            current_time += 1
            continue

        # pick whoever has the LEAST time remaining right now
        current = min(available, key=lambda p: p["remaining"])

        # if the running process changed, close off the previous bar and start a new one
        if current["pid"] != last_pid:
            if last_pid is not None:
                gantt.append((last_pid, segment_start, current_time))
            segment_start = current_time
            last_pid = current["pid"]

        current["remaining"] -= 1
        current_time += 1

        if current["remaining"] == 0:
            current["completion"] = current_time
            finished.append(current)
            gantt.append((last_pid, segment_start, current_time))
            last_pid = None

    return finished, gantt