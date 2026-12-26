# one program with a titled window and two untitled ones: one far away (like the taskbar), one over it (like a menu)
import sys, tkinter as tk, ctypes
ctypes.windll.shcore.SetProcessDpiAwareness(2)
title = sys.argv[1]
root = tk.Tk(); root.title(title); root.geometry("300x200+40+40"); root.configure(bg="#ff00ff"); root.overrideredirect(True)
bar = tk.Toplevel(root); bar.title(""); bar.overrideredirect(True); bar.geometry("1280x60+0+740"); bar.configure(bg="#0000ff")
pop = tk.Toplevel(root); pop.title(""); pop.overrideredirect(True); pop.geometry("150x100+290+60"); pop.configure(bg="#00ffff")
root.after(90000, root.destroy)
root.mainloop()
