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
        def shown(): did["box"] = None; root.after(0, lambda: did.update(box=box.get("1.0", "end-1c"))); time.sleep(.5); return did["box"] or ""
        def text(): return clip().get(13, b"").decode("utf-16-le").split("\0")[0]
        def wipe(): root.after(0, lambda: box.delete("1.0", "end")); time.sleep(.3)
        shown()
        check("a long text arrives whole, its lines too", did["box"] == code, (r, len(did["box"] or ""), (did["box"] or "")[:60])); check("in under two seconds", took < 2, took)
        check("until it is safe to give it back, the clipboard says to keep it out of the history", ns["clip_has"]("ExcludeClipboardContentFromMonitorProcessing")); time.sleep(4.5)
        back = text(); check("and the clipboard has what it had", back == "what I had copied", back[:60])
        from PIL import Image; import io
        out = io.BytesIO(); Image.new("RGB", (40, 30), (200, 30, 30)).save(out, "BMP"); dib = out.getvalue()[14:]
        ns["clip_back"]([(8, dib)]); before = clip().get(8, b"")[:len(dib)]; ns["paste_text"]("y" * 400); time.sleep(4.8); after = clip().get(8, b"")[:len(dib)]
        check("a copied picture comes back too", before == dib and after == dib, (len(before), len(after)))
        # a program that is busy, and reads the clipboard two seconds after Ctrl+V
        def late(event): root.after(2000, lambda: box.insert("end", root.clipboard_get())); return "break"
        wipe(); ns["clipboard_text"]("a private message I had copied"); root.after(0, lambda: box.bind("<Control-v>", late)); time.sleep(.3)
        ns["paste_text"]("z" * 300); time.sleep(2.2); got = shown(); check("a slow program gets the text, and never what the user had copied", got == "z" * 300, got[:60]); time.sleep(3)
        check("and the clipboard is given back after that", text() == "a private message I had copied", text()[:40]); root.after(0, lambda: box.unbind("<Control-v>"))
        # two in a row, and something copied in the meantime
        wipe(); ns["paste_text"]("one " * 60); ns["paste_text"]("two " * 60); time.sleep(5.2); check("two pastes in a row: what comes back is the user's, and not the first of the two", text() == "a private message I had copied", text()[:40])
        got = shown(); check("and both arrived", got == "one " * 60 + "two " * 60, got[:80])
        ns["paste_text"]("three " * 50); ns["clipboard_text"]("copied while it was pasting"); time.sleep(5); check("what the user copies meanwhile stays", text() == "copied while it was pasting", text()[:40])
        # what cannot be given back is left alone
        real, u, k = ns["clipboard_text"], ns["user32"], __import__("ctypes").windll.kernel32
        def marked(words, mark):
            real(words); u.OpenClipboard(None); u.SetClipboardData(u.RegisterClipboardFormatW(mark), k.GlobalAlloc(0x42, 4)); u.CloseClipboard()
        for mark in ("ExcludeClipboardContentFromMonitorProcessing", "CanUploadToCloudClipboard", "Biff12", "FileGroupDescriptorW"):
            wipe(); marked("made-up-pw", mark); number = u.GetClipboardSequenceNumber(); r = ns["paste_text"]("w" * 300)
            check(f"{mark}: not touched, so it is typed instead", r is False and u.GetClipboardSequenceNumber() == number and shown() == "", (r, did["box"][:40]))
        # a field that reads the same after the paste: it is not put there twice
        typed, pasted, now = [], [], {"text": "before"}; ns["type_text"] = lambda words: typed.append(words); ns["field_now"] = lambda: {"name": "", "text": now["text"], "simple": True}
        keep = ns["paste_text"]; ns["paste_text"] = lambda words: pasted.append(words) or True; device = ns["ScreenDevice"].__new__(ns["ScreenDevice"]); long = "word " * 100
        note = device.type(long); check("a paste that cannot be seen is told, not typed on top", note and "still reads the same" in note and not typed and len(pasted) == 1, (note, len(typed)))
        device.type(long); check("asked for again, it is typed key by key", len(typed) == 1 and len(pasted) == 1, (len(typed), len(pasted)))
        def slow(words): threading.Timer(1.2, lambda: now.update(text="before" + words)).start(); return True
        typed.clear(); ns["paste_text"] = slow; note = device.type("late " * 90); check("one that shows up a second later is fine", not note and not typed, (note, len(typed)))
    except Exception:
        import traceback; check("ran through", False, traceback.format_exc())
    print("%d/%d END" % (sum(ok), len(ok)), flush=True); os._exit(0)
threading.Thread(target=work, daemon=True).start(); root.mainloop()
