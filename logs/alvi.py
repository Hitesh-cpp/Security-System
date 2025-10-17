import tkinter as tk
from tkinter import ttk, messagebox

class Job:
    def __init__(self, job_id, burst_time, job_type):
        self.id = job_id
        self.burst_time = burst_time
        self.remaining_time = burst_time
        self.type = job_type  # 'CPU' or 'IO'
        self.dynamic_priority = self.calculate_dynamic_priority()
        self.waiting_time = 0
        self.turnaround_time = 0
        self.completed = False

    def calculate_dynamic_priority(self):
        base = 5 if self.type == 'IO' else 10
        return base + (self.burst_time // 2)


def round_robin(jobs, quantum):
    time = 0
    done = 0
    n = len(jobs)
    while done < n:
        for job in jobs:
            if not job.completed and job.remaining_time > 0:
                if job.remaining_time > quantum:
                    time += quantum
                    job.remaining_time -= quantum
                else:
                    time += job.remaining_time
                    job.waiting_time = time - job.burst_time
                    job.turnaround_time = time
                    job.remaining_time = 0
                    job.completed = True
                    done += 1


def priority_scheduling(jobs):
    jobs.sort(key=lambda job: job.dynamic_priority)
    time = 0
    for job in jobs:
        job.waiting_time = time
        time += job.burst_time
        job.turnaround_time = time


def sjf(jobs):
    jobs.sort(key=lambda job: job.burst_time)
    time = 0
    for job in jobs:
        job.waiting_time = time
        time += job.burst_time
        job.turnaround_time = time


class SchedulerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Job Scheduling Simulator")

        self.jobs = []

        self.setup_widgets()

    def setup_widgets(self):
        frame = tk.Frame(self.root)
        frame.pack(padx=10, pady=10)

        tk.Label(frame, text="Burst Time:").grid(row=0, column=0)
        self.burst_entry = tk.Entry(frame)
        self.burst_entry.grid(row=0, column=1)

        tk.Label(frame, text="Type:").grid(row=0, column=2)
        self.type_var = tk.StringVar()
        self.type_var.set("CPU")
        tk.OptionMenu(frame, self.type_var, "CPU", "IO").grid(row=0, column=3)

        tk.Button(frame, text="Add Job", command=self.add_job).grid(row=0, column=4)

        self.job_listbox = tk.Listbox(self.root, width=50)
        self.job_listbox.pack(pady=5)

        tk.Label(self.root, text="Choose Scheduling Algorithm:").pack()
        self.algorithm_var = tk.StringVar()
        self.algorithm_var.set("Round Robin")
        ttk.Combobox(self.root, textvariable=self.algorithm_var,
                     values=["Round Robin", "Priority Scheduling", "SJF"]).pack(pady=5)

        tk.Label(self.root, text="Quantum (for Round Robin only):").pack()
        self.quantum_entry = tk.Entry(self.root)
        self.quantum_entry.pack(pady=5)

        tk.Button(self.root, text="Run Scheduler", command=self.run_scheduler).pack(pady=10)

        self.result_text = tk.Text(self.root, height=15, width=80)
        self.result_text.pack(pady=10)

    def add_job(self):
        burst = self.burst_entry.get()
        job_type = self.type_var.get()

        if not burst.isdigit():
            messagebox.showerror("Invalid Input", "Burst time must be a number.")
            return

        job_id = len(self.jobs) + 1
        job = Job(job_id, int(burst), job_type)
        self.jobs.append(job)
        self.job_listbox.insert(tk.END, f"Job {job_id}: Burst={burst}, Type={job_type}")
        self.burst_entry.delete(0, tk.END)

    def run_scheduler(self):
        if not self.jobs:
            messagebox.showerror("Error", "Add at least one job first.")
            return

        choice = self.algorithm_var.get()
        quantum = self.quantum_entry.get()

        # Reset job status
        for job in self.jobs:
            job.remaining_time = job.burst_time
            job.completed = False
            job.waiting_time = 0
            job.turnaround_time = 0

        if choice == "Round Robin":
            if not quantum.isdigit():
                messagebox.showerror("Invalid Input", "Quantum must be a number.")
                return
            round_robin(self.jobs, int(quantum))
        elif choice == "Priority Scheduling":
            priority_scheduling(self.jobs)
        elif choice == "SJF":
            sjf(self.jobs)

        self.display_results()

    def display_results(self):
        self.result_text.delete(1.0, tk.END)
        show_priority = self.algorithm_var.get() != "Round Robin"
        header = "JobID\tType\tBurst\t"
        header += "Priority\t" if show_priority else ""
        header += "Wait\tTurnaround\n"
        self.result_text.insert(tk.END, header)
        for job in self.jobs:
            line = f"{job.id}\t{job.type}\t{job.burst_time}\t"
            if show_priority:
                line += f"{job.dynamic_priority}\t"
            line += f"{job.waiting_time}\t{job.turnaround_time}\n"
            self.result_text.insert(tk.END, line)


if __name__ == "__main__":
    root = tk.Tk()
    app = SchedulerApp(root)
    root.mainloop()