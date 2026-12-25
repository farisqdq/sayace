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

`reports/` tests the problem reports. The first three need no Windows, only node, Playwright and Python; a stand-in keeps the
reports in memory, so nothing reaches the real site.

    cd tests/reports && node server_test.js ../../portal && node page_test.js ../../portal 8955 /tmp && python3 tool_test.py

The `e_*.py` files there are drivers for `wine/`: start `node serve.js ../../portal PORT SHA` first, then run them with
`E_PORT` set to that port and `E_ADMIN` to the key SHA was made from.

`door/` tests the small helper that opens Ace when the phone asks and Ace is closed. `f_derive.py` and `f_sim.py` run
anywhere; `doors.sh` runs the rest under Wine with the real relay. Every other driver that starts Ace with a phone linked
has to replace `door_watch`, or a real helper is left running after the test.

`wine/words_*.py` check the status words and that every message says what to do next.

`phone/` opens the phone page in an emulated iPhone, talks to a real Ace under Wine through the real relay code, and
checks both ends. `voice/` measures how well speech is heard, with public recordings that are not kept here (CREMA-D and
LibriSpeech).

A GEMINI_API_KEY is only needed for the few parts that ask a real model. Keep it in the environment, never in a file.

`tests/phone/link/late.py 0.2` puts a delay on one of the PC's five sockets (needs only node and Python, no Wine). The phone has
to get in all the same, and with five dials.
