import tkinter as tk
from scheduler import fcfs, sjf, priority_scheduling, round_robin, srtf, add_times

import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# This list holds whatever processes the user has added so far
processes = []


def add_process():
    pid = pid_entry.get()
    arrival = int(arrival_entry.get())
    burst = int(burst_entry.get())
    priority = int(priority_entry.get())

    processes.append({
        "pid": pid, "arrival": arrival, "burst": burst, "priority": priority
    })

    process_list_box.insert(tk.END, f"{pid} | arrival={arrival} burst={burst} priority={priority}")

    pid_entry.delete(0, tk.END)
    arrival_entry.delete(0, tk.END)
    burst_entry.delete(0, tk.END)
    priority_entry.delete(0, tk.END)


def clone_processes():
    # fresh copy each time, so one algorithm's leftover data
    # (completion/waiting/turnaround/remaining) never leaks into another run
    return [dict(p) for p in processes]


def format_results(procs, label):
    lines = [f"--- {label} ---"]
    for p in procs:
        lines.append(
            f"{p['pid']} | completion: {p['completion']} "
            f"| turnaround: {p['turnaround']} | waiting: {p['waiting']}"
        )
    lines.append("")
    return "\n".join(lines)


def draw_gantt_chart(gantt, label):
    # clear whatever chart was drawn before
    for widget in chart_frame.winfo_children():
        widget.destroy()

    if not gantt:
        return

    fig, ax = plt.subplots(figsize=(6, 1.5))

    for pid, start, end in gantt:
        ax.barh(y=0, width=end - start, left=start, height=0.5, edgecolor="black")
        ax.text((start + end) / 2, 0, pid, ha="center", va="center", color="white", fontweight="bold")

    ax.set_yticks([])
    ax.set_xlabel("Time")
    ax.set_title(label)
    fig.tight_layout()

    canvas = FigureCanvasTkAgg(fig, master=chart_frame)
    canvas.draw()
    canvas.get_tk_widget().pack()
    plt.close(fig)  # avoid piling up unused figures in memory


def run_selected_algorithm():
    if not processes:
        result_box.delete("1.0", tk.END)
        result_box.insert(tk.END, "Please add at least one process first.")
        return

    algo = algo_var.get()

    if algo == "FCFS":
        procs, gantt = fcfs(clone_processes())
    elif algo == "SJF":
        procs, gantt = sjf(clone_processes())
    elif algo == "Priority":
        procs, gantt = priority_scheduling(clone_processes())
    elif algo == "Round Robin":
        procs, gantt = round_robin(clone_processes(), quantum=2)
    elif algo == "SRTF":
        procs, gantt = srtf(clone_processes())

    procs = add_times(procs)

    avg_waiting = sum(p["waiting"] for p in procs) / len(procs)
    avg_turnaround = sum(p["turnaround"] for p in procs) / len(procs)

    result_box.delete("1.0", tk.END)
    result_box.insert(tk.END, format_results(procs, algo))
    result_box.insert(tk.END, f"\nAverage Waiting Time: {avg_waiting:.2f}\n")
    result_box.insert(tk.END, f"Average Turnaround Time: {avg_turnaround:.2f}\n")

    draw_gantt_chart(gantt, algo)


def compare_all_algorithms():
    if not processes:
        result_box.delete("1.0", tk.END)
        result_box.insert(tk.END, "Please add at least one process first.")
        return

    algorithms = {
        "FCFS": lambda procs: fcfs(procs),
        "SJF": lambda procs: sjf(procs),
        "Priority": lambda procs: priority_scheduling(procs),
        "Round Robin": lambda procs: round_robin(procs, quantum=2),
        "SRTF": lambda procs: srtf(procs),
    }

    output = "--- Algorithm Comparison ---\n\n"
    output += f"{'Algorithm':<15}{'Avg Waiting':<15}{'Avg Turnaround':<15}\n"

    for name, func in algorithms.items():
        procs, gantt = func(clone_processes())
        procs = add_times(procs)
        avg_waiting = sum(p["waiting"] for p in procs) / len(procs)
        avg_turnaround = sum(p["turnaround"] for p in procs) / len(procs)
        output += f"{name:<15}{avg_waiting:<15.2f}{avg_turnaround:<15.2f}\n"

    result_box.delete("1.0", tk.END)
    result_box.insert(tk.END, output)

    # clear any leftover Gantt chart since comparison doesn't have just one
    for widget in chart_frame.winfo_children():
        widget.destroy()


# ---- Build the window ----
window = tk.Tk()
window.title("CPU Scheduling Simulator")
window.geometry("650x800")

# --- Input form ---
form_frame = tk.Frame(window)
form_frame.pack(pady=10)

tk.Label(form_frame, text="PID").grid(row=0, column=0)
pid_entry = tk.Entry(form_frame, width=8)
pid_entry.grid(row=0, column=1)

tk.Label(form_frame, text="Arrival").grid(row=0, column=2)
arrival_entry = tk.Entry(form_frame, width=8)
arrival_entry.grid(row=0, column=3)

tk.Label(form_frame, text="Burst").grid(row=0, column=4)
burst_entry = tk.Entry(form_frame, width=8)
burst_entry.grid(row=0, column=5)

tk.Label(form_frame, text="Priority").grid(row=0, column=6)
priority_entry = tk.Entry(form_frame, width=8)
priority_entry.grid(row=0, column=7)

tk.Button(form_frame, text="Add Process", command=add_process).grid(row=0, column=8, padx=10)

# --- List of added processes ---
process_list_box = tk.Listbox(window, width=70, height=5)
process_list_box.pack(pady=5)

# --- Algorithm selector ---
algo_var = tk.StringVar(value="FCFS")
algo_frame = tk.Frame(window)
algo_frame.pack(pady=5)

tk.Label(algo_frame, text="Algorithm:").pack(side="left")
for option in ["FCFS", "SJF", "Priority", "Round Robin", "SRTF"]:
    tk.Radiobutton(algo_frame, text=option, variable=algo_var, value=option).pack(side="left")

# --- Buttons ---
button_frame = tk.Frame(window)
button_frame.pack(pady=10)

tk.Button(button_frame, text="Run Algorithm", command=run_selected_algorithm).pack(side="left", padx=5)
tk.Button(button_frame, text="Compare All Algorithms", command=compare_all_algorithms).pack(side="left", padx=5)

# --- Results box ---
result_box = tk.Text(window, width=70, height=12)
result_box.pack(padx=10, pady=10)

# --- Gantt chart area ---
chart_frame = tk.Frame(window)
chart_frame.pack(padx=10, pady=10)

window.mainloop()