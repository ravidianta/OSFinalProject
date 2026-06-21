from scheduler import fcfs, sjf, priority_scheduling, round_robin, add_times


def make_processes():
    return [
        {"pid": "P1", "arrival": 0, "burst": 4, "priority": 2},
        {"pid": "P2", "arrival": 1, "burst": 3, "priority": 1},
        {"pid": "P3", "arrival": 2, "burst": 3, "priority": 3},
    ]


def print_results(processes, label, gantt):
    print(f"--- {label} ---")
    for p in processes:
        print(p["pid"], "| completion:", p["completion"],
              "| turnaround:", p["turnaround"],
              "| waiting:", p["waiting"])
    print("Gantt:", gantt)
    print()


procs, gantt = fcfs(make_processes())
print_results(add_times(procs), "FCFS", gantt)

procs, gantt = sjf(make_processes())
print_results(add_times(procs), "SJF", gantt)

procs, gantt = priority_scheduling(make_processes())
print_results(add_times(procs), "Priority", gantt)

procs, gantt = round_robin(make_processes(), quantum=2)
print_results(add_times(procs), "Round Robin (quantum=2)", gantt)