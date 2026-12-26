import ast, json, sys
src = open(sys.argv[1], encoding="utf-8").read(); out = {}
for node in ast.parse(src).body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") in ("ARTICLE_SCRIPT", "WATCH_PAGE_SCRIPT", "PAGE_WORDS_SCRIPT"):
        out[node.targets[0].id] = ast.literal_eval(node.value)
json.dump(out, open(sys.argv[2], "w"))
