"""A two-page quiz: page 1 ends in Next, page 2 in Submit quiz. Logs every click."""
import time, tkinter as tk
log = open(r"Z:\opt\ace-rig\win\quiz.log", "a")
T0 = time.time()
def say(*a): print(round(time.time() - T0, 1), *a, file=log, flush=True)
PAGES = [
    [("Which planet is known as the Red Planet?", ["Venus", "Jupiter", "Mars", "Saturn"]),
     ("What is 7 x 8?", ["54", "56", "64", "48"]),
     ("Which gas do plants absorb from the air?", ["Oxygen", "Nitrogen", "Carbon dioxide", "Helium"])],
    [("Who wrote Romeo and Juliet?", ["Charles Dickens", "William Shakespeare", "Jane Austen", "Mark Twain"]),
     ("What is the capital of Japan?", ["Seoul", "Beijing", "Bangkok", "Tokyo"]),
     ("How many sides does a hexagon have?", ["5", "6", "7", "8"])],
]
top = tk.Tk(); top.geometry("760x520+60+140"); top.title("Quiz")
canvas = tk.Canvas(top, bg="white", highlightthickness=0); bar = tk.Scrollbar(top, command=canvas.yview)
canvas.configure(yscrollcommand=bar.set, yscrollincrement=60); bar.pack(side="right", fill="y"); canvas.pack(fill="both", expand=True)
root = tk.Frame(canvas, bg="white"); canvas.create_window(0, 0, window=root, anchor="nw")
root.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
top.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-e.delta / 120), "units"))
picked = {}
def show(page):
    for child in root.winfo_children(): child.destroy()
    canvas.yview_moveto(0)
    tk.Label(root, text=f"Section {page + 1} of 2", bg="white", fg="#666", font=("Arial", 11)).pack(anchor="w", padx=30, pady=(16, 0))
    for n, (question, options) in enumerate(PAGES[page], 1 + 3 * page):
        tk.Label(root, text=f"{n}. {question}", bg="white", font=("Arial", 16, "bold")).pack(anchor="w", padx=30, pady=(22, 8))
        var = tk.StringVar(value=""); picked[n] = var
        for letter, name in zip("ABCD", options):
            tk.Radiobutton(root, text=f"{letter}) {name}", variable=var, value=name, bg="white", font=("Arial", 14),
                           command=lambda n=n, name=name: say("selected", n, name)).pack(anchor="w", padx=44, pady=3)
    if page == 0:
        tk.Button(root, text="Next", font=("Arial", 14), width=14, command=lambda: (say("next pressed"), show(1))).pack(anchor="w", padx=40, pady=28)
    else:
        tk.Button(root, text="Submit quiz", font=("Arial", 14), width=14,
                  command=lambda: say("submitted", [picked[n].get() for n in sorted(picked)])).pack(anchor="w", padx=40, pady=28)
show(0); say("quiz up"); top.mainloop()
