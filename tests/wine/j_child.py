import sys, tkinter as tk, json, time, os, ctypes
ctypes.windll.shcore.SetProcessDpiAwareness(2)
title, colour, x, y, w, h, log = sys.argv[1:8]
root = tk.Tk(); root.title(title); root.geometry("%sx%s+%s+%s" % (w, h, x, y)); root.configure(bg=colour); root.overrideredirect(True)
got = {"clicks": 0, "keys": "", "wheel": 0}
def save():
    open(log, "w").write(json.dumps(got))
def click(e): got["clicks"] += 1; entry.focus_set(); save()
entry = tk.Entry(root, width=8, bg=colour, fg=colour, insertbackground=colour, highlightthickness=0, bd=0)
entry.place(x=4, y=4); entry.focus_set()
root.bind_all("<Button-1>", click)
root.bind_all("<MouseWheel>", lambda e: (got.__setitem__("wheel", got["wheel"] + 1), save()))
root.bind_all("<KeyRelease>", lambda e: (got.__setitem__("keys", entry.get() + ("|" + e.keysym)), save()))
save()
root.after(120000, root.destroy)
root.mainloop()
