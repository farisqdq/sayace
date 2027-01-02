# Tests

From quick to slow.

`unit/` runs anywhere with plain Python. Each file pulls the functions it needs out of `screen_answer.pyw`, so it always
tests the code in this repository. `test_xlsx.py` also needs `pip install openpyxl` (for the test only, never for Ace).

    cd tests/unit && for t in schedules_and_limits.py test_*.py; do python3 $t | tail -1; done

`wine/` runs the real app on Linux, under Wine, with the AI, the microphone and the browser replaced by stand-ins. The
drivers expect a rig at `/opt/ace-rig`:

- `/opt/ace-rig/win` is this folder (a link will do), with Windows' Python 3.12 from NuGet unpacked in `win/pynuget`
  and the packages from `site/wheels.txt` installed into it.
- Wine prefixes at `/root/wp`, `/root/wp2` and `/root/wp3`, each with Ace's speech files fetched once (start Ace there
  and let it finish).

`one.sh PREFIX DISPLAY DRIVER PART NAME SECONDS` runs one driver, and what it prints lands in `r51_NAME.out`.
`run.sh` runs all of them on three prefixes side by side and prints a line for each. Never run two drivers on one prefix
at the same time, or more than three in all: the voice tests are timed, and a busy machine makes them fail for no reason.

`pages/video/check.py` lets the real Chromium read the captions of its own test pages, one for each way a page can offer them (needs ffmpeg).
`wine/s_who.py` is the line under a reply that Gemini had to write for Claude, in the chat, a call, on the phone and after a job, and "who answered that".

`unit/test_own.py`, `wine/p_name.py` and `E_OWN=1 wine/ear2.py` (through a real recording device) are a name of the user's own for Ace: what counts as it, what stays as it was said, and learning it.
`wine/video.sh PREFIX DISPLAY` does the same through the whole app, and `wine/o_back.py` goes back a version for real, restart and all. `wine/p_guest.py` is guest mode: PART=0 then PART=1 on the same prefix (the second is Ace started again), and PART=2 on its own. `wine/q_room.py` is who a sentence in a call was meant for: what is left alone, what never is, goodbyes, and what was asked for just before something else was said (the rules alone: `unit/test_room.py`).

`unit/test_early.py` and `wine/t_early.sh PREFIX DISPLAY` are about a job that acts while Claude is still writing: a real form in Chromium, what never starts early,
and what happens when the page changes, Claude breaks off or the user speaks in the middle.

`mind/t_owed.py` is "which emails need an answer" and "answer the second one": plain Python with a pretend Gmail, and who a draft may go to.
`REAL=1 python3 mind/t_owed.py` lets the real Claude Code read a made-up mailbox (`mind/t_mailbox.py`), with a mail in it that gives orders.
`mind/t_app.py` is the same and the other connected apps in the whole app.

`reports/` tests the problem reports. The first three need no Windows, only node, Playwright and Python; a stand-in keeps the
reports in memory, so nothing reaches the real site.

    cd tests/reports && node server_test.js ../../portal && node page_test.js ../../portal 8955 /tmp && python3 tool_test.py

The `e_*.py` files there are drivers for `wine/`: start `node serve.js ../../portal PORT SHA` first, then run them with
`E_PORT` set to that port and `E_ADMIN` to the key SHA was made from.

`door/` tests the small helper that opens Ace when the phone asks and Ace is closed. `f_derive.py` and `f_sim.py` run
anywhere; `doors.sh` runs the rest under Wine with the real relay. Every other driver that starts Ace with a phone linked
has to replace `door_watch`, or a real helper is left running after the test.

The `h_*.py` drivers in `wine/` are about jobs: cut off and carried on (`h_crash1.py`, then `h_crash2.py` with `H_KEEP=1`),
reminders, and "when that finishes". They keep their own data folder and never sleep or shut down anything. The `i_*.py`
drivers are about reading and watching pages (`i_watch.py` runs as part 1, then part 2). The `j_*.py` drivers are about the never look
list; `j_move.py` drags windows about while pictures are taken, and is started through `j_desk.py`:

    J_DRIVE=j_move.py J_PART=slow J_SECS=60 bash one.sh wp 520 j_desk.py 0 move 110

(`J_PART` can also be `steady` or `wild`.) `k_join.py` checks where these three meet. `call.py`, `barge.py` and `noise.py` have to be run
after any change, also one that has nothing to do with hearing: a name used twice once stopped Ace hearing anything.

The `l_*.py` drivers are about what a job asks before it acts (`l_gate.py`: paying, commands, programs, saved sign-ins, deleting for
good) and "walk me through this" and "find the lease with the pet rule" (`l_walk.py`). `TMPDIR` has to be unset, or `wineserver`
crashes on a long path.

`ear1.py` says "hey Ace", "yo Ace" and "Ace" to a stand-in microphone (`E_LEVEL=raw|old|dead|error`: what Windows says about
the loudness). `real_ears.sh PREFIX DISPLAY` does the same, and the Talk key, through a real recording device. Run it after any change
to how sound is recorded: every other voice test replaces the microphone, and all of them passed while Ace was deaf on real PCs.
Loudness is 0 to 32767 everywhere.

`first_ears.sh PREFIX DISPLAY TAG 0 40 75` says "Hey Ace" in the first moments after Ace starts to listen, then talks over what Ace says:
the numbers are how much of Ace's own voice comes back into the microphone, in percent (0 is headphones). `NOFIRST=1` leaves out the first part.
Run it alone, on a quiet machine. `l_draft.py` is "check my essay against the rubric" and "are you sure".

`pages/` reads made-up pages in a real Chromium, with the scripts Ace uses:

    cd tests/pages && python3 scripts.py ../../screen_answer.pyw scripts.json && node run.js && python3 check.py && python3 browser.py 90

`wine/words_*.py` check the status words and that every message says what to do next.

`phone/` opens the phone page in an emulated iPhone, talks to a real Ace under Wine through the real relay code, and
checks both ends. `voice/` measures how well speech is heard, with public recordings that are not kept here (CREMA-D and
LibriSpeech).

A GEMINI_API_KEY is only needed for the few parts that ask a real model. Keep it in the environment, never in a file.

`tests/phone/link/late.py 0.2` puts a delay on one of the PC's five sockets (needs only node and Python, no Wine). The phone has
to get in all the same, and with five dials.

`board/` tests "look it up", the camera look and brainstorming. `unit_board.py`, `words.py`, `fit.py` and `layout.py` need only
Python, Pillow and the Inter fonts. The `s_*.py` files are drivers for `wine/`; pages, camera and Claude are stand-ins
(`s_fake_claude.py` must lie next to them), nothing is fetched from the internet. They write small files next to themselves, so
give each group its own copy of the folder. `s_board5.py` needs a screen of 1920 by 1080.

    cd tests/board && for t in unit_board words fit layout; do python3 $t.py | grep -c PASS; done
- `tests/unit/test_race.py`: a step of a job never waits for a Claude that says nothing (stand-in processes that hang, are busy, write for long).
- `tests/wine/again.py`: loud and late speakers in a call. Ace must not hear itself, stop, and say the sentence again. The player there behaves
  the way Microsoft describes: a sound played the plain way cannot be ended.
- `tests/wine/paste.py`: long text is pasted, and the clipboard gets back what it held: also with a program that reads it late, with two
  pastes in a row, with a password manager's marks on it, and when the field reads the same afterwards.
- `tests/unit/test_essay.py`, `tests/unit/test_mic.py` and `tests/wine/n_essay.py`: "help me plan my essay" (nothing in the outline that the student
  did not say) and "test my microphone", typed, in a call and from the phone.
- `tests/wine/barge.py` differs a little from run to run, as the sound does. Compare three runs of the new version with three of the last one,
  side by side, before you believe a single failure or a single pass.
- `tests/wine/first_ears.py` checks what 5.67 did with the first words after a start. 5.68 took that out again, so some of it fails now.
