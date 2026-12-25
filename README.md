# Ace

Ace is an assistant for a Windows PC. It answers what is on the screen, does jobs in the browser and in apps, listens
for its name, talks back, runs a Samsung TV, and can be reached from a phone. The site is [sayace.app](https://sayace.app).

It uses the Claude Code that is already installed and signed in on the PC, or a Gemini key the user puts in. Speech is
turned into words, and words into speech, on the PC itself.

## What is where

| Path | What it is |
| --- | --- |
| `screen_answer.pyw` | All of Ace: one Python file, tkinter for the windows and ctypes for Windows itself |
| `launcher.pyw` | What the installed program runs: it downloads the newest `screen_answer.pyw`, checks it and starts it |
| `site/index.html` | The page at sayace.app |
| `site/build.sh`, `packer/`, `stub/`, `setup/`, `wheels.txt` | How the exe and the installer are made |
| `site/release.sh` | What a deployment runs to publish a new version |
| `portal/` | The phone page at my.sayace.app, and the relay between a phone and the PC |
| `portal/api/reports.js`, `tools/reports.py` | Problem reports: where Ace sends them, and how to read them |
| `CLAUDE.md` | How Claude works on Ace: reports first, what never changes, how a version is shipped |
| `tests/` | See `tests/README.md` |
| `build.py` | Checks, builds and releases |

## Run it from this folder

On Windows, with Python 3.12:

    pip install -r requirements.txt
    python screen_answer.pyw

## Check and build

    python build.py check
    python build.py exe
    python build.py release

`check` makes sure everything compiles, that no key or password is in any file, and that the app only imports what
installed copies have. `exe` builds `dist/ScreenAnswer.exe` and `dist/AceSetup.exe`; it needs bash, curl and Go, and
fetches Python and the libraries itself. `release` writes the two small files a deployment needs to publish this commit.

## How a new version reaches people

An installed Ace downloads the app's file from the update site each time it starts. A deployment takes that file from a
commit in this repository and publishes it only if its fingerprint is the one written down for the release. If anything
is off, the version that is live stays.

## What Ace will not do

These hold in every version, whoever asks for a change:

- It asks before paying or buying anything and before running a command, every time.
- It never types card numbers or bank details.
- Saved sign-ins, the voiceprint and phone keys are encrypted by Windows on the PC, and never go to an AI, into a log or
  into a report.
- It does not hide itself from screen sharing or recording, and does not get around bot checks or anti-cheat.
