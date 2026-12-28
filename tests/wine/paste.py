"""A long text is pasted into the field in front, and the clipboard gets back what it held."""
import os, subprocess, sys, threading, time
ns = {"__name__": "sa"}; exec(compile(open(os.environ["APP"], encoding="utf-8").read(), "screen_answer", "exec"), ns)
ok = []
def check(name, good, extra=""): ok.append(bool(good)); print(("PASS " if good else "FAIL ") + name, extra if not good else "", flush=True)
def clip():
    kept = ns["clip_keep"](); return dict(kept or [])
import tkinter as tk
root = tk.Tk(); root.title("A plain editor"); box = tk.Text(root, width=90, height=30); box.pack(); root.update(); box.focus_force(); did = {}
def work():
    try:
        time.sleep(1.5); code = "local a = 1\n" * 3 + "print('" + "x" * 1500 + "')\nend"
        ns["clipboard_text"]("what I had copied"); t = time.time(); r = ns["paste_text"](code); took = time.time() - t; time.sleep(.5)
        did["box"] = None; root.after(0, lambda: did.update(box=box.get("1.0", "end-1c"))); time.sleep(.5)
        check("a long text arrives whole, its lines too", did["box"] == code, (r, len(did["box"] or ""), (did["box"] or "")[:60])); check("in under two seconds", took < 2, took)
        back = clip().get(13, b"").decode("utf-16-le").split("\0")[0]; check("and the clipboard has what it had", back == "what I had copied", back[:60])
        from PIL import Image; import io
        out = io.BytesIO(); Image.new("RGB", (40, 30), (200, 30, 30)).save(out, "BMP"); dib = out.getvalue()[14:]
        ns["clip_back"]([(8, dib)]); before = clip().get(8, b"")[:len(dib)]; ns["paste_text"]("y" * 400); after = clip().get(8, b"")[:len(dib)]
        check("a copied picture comes back too", before == dib and after == dib, (len(before), len(after)))
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
threading.Thread(target=work, daemon=True).start(); root.mainloop()
