import re, time, json, os, datetime, calendar
src=open(__import__('pathlib').Path(__file__).resolve().parents[2]/'screen_answer.pyw',encoding='utf-8').read()
def cut(a,b): i=src.index(a); return src[i:src.index(b,i)]
ns={'re':re,'time':time,'json':json,'os':os}
exec(cut('SMALL_NUMBERS = {','def digits_for_words'),ns)
exec(cut('LIMIT = {"until"','def run_claude('),ns)
P=ns['plan_limit']; L=ns['LIMIT']; bad=0
def chk(name, ok, extra=""):
    global bad
    if not ok: bad+=1
    print(("ok  " if ok else "BAD ")+name, extra if not ok else "")
now=time.time()
for msg in ["You've hit your 5-hour limit · resets 7:30am (UTC)", "You've hit your session limit · resets 3pm", "Claude usage limit reached. Your limit will reset at 3pm (America/New_York).",
            "Claude AI usage limit reached|%d" % (now+5000), "You've hit your weekly limit · resets Dec 28, 9am (America/Chicago)", "You've reached your usage limit. Limit resets 11:15pm.", "You're out of extra usage · resets 2am"]:
    L.update(until=0,check=0,told=0); got=P(msg); chk("limit: "+msg[:44], got and L["until"]>now and L["check"]<=now+1801, (got, L)); print("      ->", time.strftime("%a %H:%M", time.localtime(L["until"])), "|", ns['limit_line'](), "|", ns['limit_line']())
for msg in ["The speed limit is 65.", "", "Here is your essay about rate limits. " + "word "*200, "You can reset your password at 3pm.", "I hit the gym at 5pm", "Your limit is fine"]:
    L.update(until=0,check=0); chk("not a limit: "+msg[:30], not P(msg) and not ns['limited']())
L.update(until=now+100,check=now+100,told=0); chk("job stop", "Claude plan has run out" in ns['limit_stop']("do x","Stopped: RuntimeError: Claude did not answer") and L["job"]=="do x"); chk("user stop untouched", ns['limit_stop']("x","Stopped.")=="Stopped." and ns['limit_stop']("x","Done it.")=="Done it.")
exec(cut('def days_text(kind):','# ----- the phone portal. A phone that was connected here'),ns)
R=ns['read_schedule']
T=[("every day at 8am check my assignments",("daily","08:00","check my assignments")),("check my assignments every weekday at 7:30",("weekdays","07:30","check my assignments")),
("every morning give me my rundown",("daily","08:00","give me my rundown")),("every Monday at 8am check my grades",("mon","08:00","check my grades")),("check my grades every monday at 7:30 pm",("mon","19:30","check my grades")),
("every monday and thursday at 9am email me the open invoices",("mon,thu","09:00","email me the open invoices")),("on fridays at 5pm back up my invoices",("fri","17:00","back up my invoices")),
("on the 1st of every month at 9am send the rent reminders",("month:1","09:00","send the rent reminders")),("every month on the 15th at 10 am pay the water bill reminder",("month:15","10:00","pay the water bill reminder")),
("on the last day of every month at 6pm total the hours",("month:31","18:00","total the hours")),("every 2 hours check the page for new jobs",("hours:2","","check the page for new jobs")),("check my inbox every hour",("hours:1","","check my inbox")),
("every other hour look for new orders",("hours:2","","look for new orders")),("weekly on sunday at 7pm plan my week",("sun","19:00","plan my week")),("every tuesday check the bins",("tue","08:00","check the bins")),
("every sunset I take a photo",None),("on monday email the invoice",None),("what happens every month",None),("remind me on the 1st of the month",None),("every month I get paid on the 1st",None),("open chrome",None),("every 30 hours do it now",None),("each saturday at 10am wash the truck list",("sat","10:00","wash the truck list")),("every monday morning",None)]
for q,w in T:
    g=R(q); chk("read: "+q, g==w, g)
D=ns['days_text']; print(D("mon,thu"),"|",D("month:1"),"|",D("month:22"),"|",D("month:31"),"|",D("hours:2"),"|",D("hours:1"),"|",D("daily"),"|",D("mon,wed,fri"))
due=ns['plan_due']; ts=lambda *a: datetime.datetime(*a).timestamp()
p={"days":"mon","at":"08:00","ran":ts(2026,12,25,12,0)}
chk("weekly: not due before Monday", not due(p, ts(2026,12,27,23,0)) and not due(p, ts(2026,12,28,7,59))); chk("weekly: due Monday 8:00", due(p, ts(2026,12,28,8,0))); chk("weekly: missed, due on Wednesday", due(p, ts(2026,12,30,15,0)))
p["ran"]=ts(2026,12,30,15,0); chk("weekly: once only", not due(p, ts(2027,1,3,9,0)) and due(p, ts(2027,1,4,8,1)))
m={"days":"month:31","at":"18:00","ran":ts(2027,1,31,18,1)}; chk("monthly: last day of February", not due(m, ts(2027,2,28,17,0)) and due(m, ts(2027,2,28,18,0)))
m={"days":"month:1","at":"09:00","ran":ts(2026,12,25,12,0)}; chk("monthly: the 1st, and a missed one later", due(m, ts(2027,1,1,9,0)) and due(m, ts(2027,1,20,9,0)) and not due(m, ts(2026,12,31,23,0)))
h={"days":"hours:2","ran":now-7100}; chk("hours", not due(h, now) and due(h, now+200))
print(ns['plan_next'](p, ts(2027,1,1,9,0)),"|",ns['plan_next'](m, ts(2026,12,25,13,0)),"|",ns['plan_next'](h),"|",ns['plan_next']({"days":"daily","at":"23:59","last":""}),"|",ns['plan_next']({"days":"weekdays","at":"00:01","last":time.strftime("%Y-%m-%d")}), "|", ns['plan_when'](p), "|", ns['plan_when'](h))
d3=time.strftime("%a").lower()
print("today?", ns['plan_today']({"days":"daily","at":"08:00"}), ns['plan_today']({"days":d3,"at":"08:00"}), ns['plan_today']({"days":"hours:2"}), ns['plan_today']({"days":"month:%d"%((datetime.date.today().day%28)+1),"at":"08:00"}))
print("bad:",bad)
