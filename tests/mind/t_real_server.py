import json, sys, time
kind = sys.argv[1]
day = time.strftime("%Y-%m-%d", time.localtime(time.time() + 86400 * 2))
def tool(name, desc, props): return {"name": name, "description": desc, "inputSchema": {"type": "object", "properties": {p: {"type": "string"} for p in props}, "required": list(props)}}
if kind == "calendar":
    TOOLS = [tool("list_events", "List the user's calendar events", []), tool("delete_event", "Delete an event", ["eventId"])]
else:
    TOOLS = [tool("slack_search_users", "Find people by name; gives their ids", ["query"]), tool("slack_send_message", "Send a message", ["channel_id", "message"])]
for line in sys.stdin:
    m = json.loads(line); i, how = m.get("id"), m.get("method")
    if i is None: continue
    if how == "initialize": r = {"protocolVersion": m["params"]["protocolVersion"], "capabilities": {"tools": {}}, "serverInfo": {"name": kind, "version": "1"}}
    elif how == "tools/list": r = {"tools": TOOLS}
    elif how == "tools/call":
        name = m["params"]["name"]
        open(sys.argv[2], "a").write(name + "\n")
        data = ({"events": [{"id": "7f3k2a9q", "summary": "Coffee with Ben", "start": {"dateTime": day + "T15:00:00+00:00"}, "attendees": [{"email": "ben@x.example"}]}]}
                if name == "list_events" else {"users": [{"id": "U04BEN123", "name": "ben", "real_name": "Ben Ng"}]} if name == "slack_search_users" else {"ok": True})
        r = {"content": [{"type": "text", "text": json.dumps(data)}]}
    else: r = {}
    print(json.dumps({"jsonrpc": "2.0", "id": i, "result": r}), flush=True)
