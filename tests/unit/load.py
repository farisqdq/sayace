"""Pull the named functions and constants out of screen_answer.pyw so they can run on Linux."""
import ast, os, sys, re, json, time, zipfile, html, io, csv, struct, tempfile, shutil, threading
from pathlib import Path
APP = str(Path(__file__).resolve().parents[2] / "screen_answer.pyw")
def load(names, extra=None):
    tree = ast.parse(open(APP, encoding="utf-8").read())
    keep = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names:
            keep.append(node)
        elif isinstance(node, ast.Assign) and any(getattr(t, "id", None) in names for t in node.targets):
            keep.append(node)
    ns = {k: v for k, v in globals().items() if k in "os re json time zipfile html io csv struct tempfile shutil threading Path".split()}
    ns["did_undo"] = ns["did"] = lambda *a: None  # the activity log is tested on its own
    ns.update(extra or {})
    exec(compile(ast.Module(body=keep, type_ignores=[]), APP, "exec"), ns)
    missing = [n for n in names if n not in ns]
    assert not missing, missing
    return ns
