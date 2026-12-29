"""The captions Ace reads off a page, in the real Chromium: one page for each way they are offered, and some that only look like it.
Needs node with Playwright, and ffmpeg for a silent clip. Run: python3 check.py"""
import ast, json, os, pathlib, re, subprocess, sys, tempfile, time, urllib.parse
here = pathlib.Path(__file__).parent; out = pathlib.Path(tempfile.mkdtemp())
sys.path.insert(0, str(here.parents[1] / "unit"))
from load import load, APP
say = ["Welcome back everyone, today we look at how water moves through a cell wall.", "Osmosis is the movement of water through a membrane toward the side with more salt.",
       "Think of a potato slice in salty water, it goes soft because water leaves it.", "The formula for water potential is psi equals psi s plus psi p.",
       "This will be on the test, so write it down now please.", "Next we compare that to diffusion, which needs no membrane at all.",
       "Diffusion is just particles spreading out from where there are many of them.", "Active transport is different because it costs the cell energy as ATP.",
       "The sodium pump moves three sodium out for every two potassium in.", "That is all for today, see you on Thursday for the lab."]
clock = lambda s: f"{s // 60}:{s % 60:02}"
stamp = lambda s: f"00:{s // 60:02}:{s % 60:02}.000"
page = lambda title, body: f"<!doctype html><meta charset=utf-8><title>{title}</title><body>{body}</body>"
clip = "<video width=640 height=360 src=/clip.webm>{}</video>"
def write(name, text): (out / name).write_text(text, encoding="utf-8")
write("caps.vtt", "WEBVTT\n\n" + "\n".join(f"{stamp(i * 30)} --> {stamp(i * 30 + 28)}\n<v Teacher>{t}</v>\n" for i, t in enumerate(say)))
write("roll.vtt", "WEBVTT\n\n" + "\n".join(f"{stamp(i * 30)} --> {stamp(i * 30 + 28)}\n{say[i - 1] + chr(10) if i else ''}{t}\n" for i, t in enumerate(say)))
write("es.vtt", "WEBVTT\n\n" + "\n".join(f"{stamp(i * 30)} --> {stamp(i * 30 + 28)}\nhola {i}\n" for i in range(10)))
write("track.html", page("(2) Cell transport - Biology class", "<nav>MENUWORD</nav>" + clip.format("<track kind=subtitles srclang=es src=/es.vtt><track kind=subtitles srclang=en src=/caps.vtt>")))
write("roll.html", page("Rolling captions | School", clip.format("<track kind=captions srclang=en src=/roll.vtt>")))
write("frame.html", page("Lesson 4", "<h1>Lesson 4</h1><iframe src=/track.html width=700 height=400></iframe>"))
write("written.html", page("Lecture 3: Osmosis | Open School", clip.format("") + "<div id=t>" + "".join(
    f"<div class=line><button>{clock(i * 30)}</button><span>{t}</span></div>" for i, t in enumerate(say)) + "</div><footer>FOOTWORD</footer>"))
write("schedule.html", page("Bell schedule", "<table>" + "".join(f"<tr><td>{8 + i // 2}:{'30' if i % 2 else '00'} am</td><td>Room {i} is open for study and quiet reading today</td></tr>" for i in range(12)) + "</table>"))
write("agenda.html", page("Class agenda", "<h1>Agenda</h1>" + "".join(f"<p>{i * 5 // 60}:{i * 5 % 60:02} {t}</p>" for i, t in enumerate(say))))
write("plan.html", page("Week 6 - Canvas", '<iframe width=560 height=315 src="about:blank"></iframe>' + "".join(f"<p>{9 + i}:00 {t}</p>" for i, t in enumerate(say))))
write("playlist.html", page("All lessons", clip.format("") + "<ul>" + "".join(f"<li>{(i * 7) % 13}:{(i * 17) % 60:02} Lesson number {i} is about something else entirely</li>" for i in range(14)) + "</ul>"))
write("embed.html", page("Week 6 - Canvas", '<p>Watch this:</p><iframe width=560 height=315 src="https://www.youtube.com/embed/aaaaaaaaaaa?rel=0"></iframe>'))
write("novideo.html", page("Syllabus", "<p>Read chapter four before Thursday and bring a calculator.</p>"))
side = "<ul>" + "".join(f"<li>{3 + i}:1{i} A suggested video with quite a long title in the side list</li>" for i in range(9)) + "</ul>"
old = "".join(f'<ytd-transcript-segment-renderer style="display:block"><div class=segment-timestamp>{clock(i * 30)}</div><yt-formatted-string>{t}</yt-formatted-string></ytd-transcript-segment-renderer>' for i, t in enumerate(say))
new = "".join(f'<transcript-segment-view-model style="display:block"><div aria-hidden=true>{clock(i * 30)}</div><div>{i // 2} minutes, {i * 30 % 60} seconds</div><span role=text>{t}</span></transcript-segment-view-model>' for i, t in enumerate(say))
tube = lambda rows, shows: page("(3) Osmosis in five minutes - YouTube", clip.format("") + f'<ytd-video-description-transcript-section-renderer><button onclick="setTimeout(show, 700)">Show transcript</button></ytd-video-description-transcript-section-renderer>{side}'
    "<ytd-engagement-panel-section-list-renderer id=p style=\"display:none\"><div id=visibility-button><button onclick=\"p.style.display='none';window.shut=1\">x</button></div>"
    + rows + f"</ytd-engagement-panel-section-list-renderer><script>function show(){{p.style.display='{'block' if shows else 'none'}'}}</script>")
write("yt_old.html", tube(old, True)); write("yt_new.html", tube(new, True)); write("yt_late.html", tube(old, False)); write("yt_none.html", page("A song - YouTube", clip.format("") + side))
subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=black:s=64x36:r=1:d=300", "-c:v", "libvpx", str(out / "clip.webm")], check=True)
script = next(ast.literal_eval(node.value) for node in ast.parse(open(APP, encoding="utf-8").read()).body
              if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "VIDEO_SCRIPT")
write("script.json", json.dumps(script))
subprocess.run(["node", str(here / "run.js"), str(out)], check=True)
got = json.loads((out / "out.json").read_text())
ns = load(["VIDEO", "VIDEO_FILE", "VIDEO_SCRIPT", "VIDEO_CANT", "video_time", "video_lines", "video_told", "video_same", "video_fetch", "video_missing"],
          {"DATA_DIR": out, "urllib": urllib, "private_page": lambda device: "", "kept_load": lambda *a: [], "kept_save": lambda *a: None, "log_error": print})
bad = 0
def check(name, good, extra=""):
    global bad
    bad += not good; print(("PASS " if good else "FAIL ") + name, "" if good else str(extra)[:900])
class Page:
    def __init__(self, name): self.name = name
    def call(self, method, **params): return {"result": {"value": got[self.name]["read"]}}
def fetch(name):
    ns["VIDEO"].update(name="", lines=[]); return ns["video_fetch"](Page(name)), ns["VIDEO"]["name"], [text for _at, text in ns["VIDEO"]["lines"]], [at for at, _text in ns["VIDEO"]["lines"]]
times = [i * 30 for i in range(10)]
for name, title in (("track", "Cell transport"), ("roll", "Rolling captions"), ("frame", "Lesson 4"), ("written", "Lecture 3: Osmosis"), ("yt_old", "Osmosis in five minutes"), ("yt_new", "Osmosis in five minutes")):
    wrong, called, words, at = fetch(name)
    check(f"{name}: every sentence once, at its time", not wrong and words == say and at == times, (wrong, words, at, got[name]["read"][2]))
    check(f"{name}: the video's name", called == title, called)
    check(f"{name}: quick", got[name]["ms"] < 4000, got[name]["ms"])
check("the length is the video's own", abs(got["track"]["read"][4] - 300) < 2, got["track"]["read"][4])
check("the captions are left as they were: off", got["track"]["modes"] == ["disabled", "disabled"], got["track"]["modes"])
check("the transcript is closed again", got["yt_old"]["shut"] == 1 and got["yt_new"]["shut"] == 1)
for name, part in (("schedule", "I don't see a video"), ("agenda", "I don't see a video"), ("plan", ""), ("playlist", "no captions I can read"), ("novideo", "I don't see a video"), ("yt_none", "no captions I can read"), ("yt_late", "The transcript didn't open"),
                   ("embed", "https://www.youtube.com/watch?v=aaaaaaaaaaa")):
    wrong = fetch(name)[0]; check(f"{name}: {part or 'nothing is read as captions'}", wrong and part in wrong, wrong)
print("all good" if not bad else f"{bad} bad")
