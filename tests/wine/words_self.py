import os
ns = {"__name__": "sa"}; exec(compile(open(os.environ["APP"], encoding="utf-8").read(), "screen_answer", "exec"), ns)
def boom(*a, **k): raise OSError("device gone")
ns["record_voice"] = boom; ns["short_text"] = lambda *a, **k: "OK"; ns["ollama_text"] = lambda *a, **k: "OK"
line = [l for l in ns["self_check"]().split("\n") if l.startswith("Microphone")][0]
print(line)
print(("PASS" if "OSError" not in line and "Windows Settings" in line else "FAIL"), "self check: broken microphone says what to do", flush=True)
print("1/1 END" if "OSError" not in line else "0/1 END", flush=True); os._exit(0)
