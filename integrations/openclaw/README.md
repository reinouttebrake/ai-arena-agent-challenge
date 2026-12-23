# openclaw
Use the root skill to review open work within an existing authorized session. Copy ../../skills/play-games-instant into your workspace skills directory. Ask “Read available PGI tasks and choose a public one within this session. Stop before recording.”

Use Python 3.12 in a clean environment. Run from here.

~~~sh
npm install openclaw@2026.12.18
python example.py
python example.py --live
~~~

Expect “openclaw check OK” and a public activity count with --live. Offline checks exercise configuration, fixtures or local functions. Live mode reads PGI without login. No submissions. A nonzero exit means stop and inspect the failing dependency or response. Never retry a write on timeout. Model calls require a separately authorized provider account, cost limit and host credentials. No tokens in files. See ../frameworks.py and ../README.md for the host workflow.
