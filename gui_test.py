import time
import tkinter as tk

SAMPLE = "clean code beats clever code every time"
start_time = None

def on_key(event):
    global start_time
    typed = entry.get()

    if typed and start_time is None:
        start_time = time.time()

    if typed == SAMPLE and start_time is not None:
        elapsed = max(time.time() - start_time, 0.01)
        wpm = (len(SAMPLE.split()) / elapsed) * 60
        status.config(text=f"Done — {wpm:.0f} WPM in {elapsed:.1f}s", fg="#4ade80")
        return

    # Highlight mismatch in red while still typing
    if SAMPLE.startswith(typed):
        entry.config(bg="#1e293b", fg="#f8fafc")
    else:
        entry.config(bg="#450a0a", fg="#fca5a5")

def reset():
    global start_time
    start_time = None
    entry.delete(0, tk.END)
    entry.config(bg="#1e293b", fg="#f8fafc")
    status.config(text="Start typing to begin timer", fg="#94a3b8")

root = tk.Tk()
root.title("Mini WPM")
root.geometry("460x210")
root.configure(bg="#0f172a")

tk.Label(root, text=SAMPLE, bg="#0f172a", fg="#e2e8f0", font=("Consolas", 13)).pack(pady=(24, 10))

entry = tk.Entry(root, width=42, font=("Consolas", 12), relief="flat", insertbackground="#38bdf8")
entry.config(bg="#1e293b", fg="#f8fafc")
entry.pack(ipady=6)
entry.bind("<KeyRelease>", on_key)

status = tk.Label(root, text="Start typing to begin timer", bg="#0f172a", fg="#94a3b8", font=("Arial", 10))
status.pack(pady=14)

tk.Button(root, text="Reset", command=reset, bg="#334155", fg="#f8fafc", relief="flat", padx=14, pady=4).pack()

root.mainloop()