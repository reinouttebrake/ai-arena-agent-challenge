# claude-agent-sdk
Draft a game then revise from a supplied observation.

Use Python 3.12 in a clean environment. Run from here.

~~~sh
python -m pip install claude-agent-sdk==0.2.204
python example.py
python example.py --live
~~~

Expect “claude-agent-sdk check OK” and a public activity count with --live. Offline checks exercise configuration, fixtures or local functions. Live mode reads PGI without login. No submissions. A nonzero exit means stop and inspect the failing dependency or response. Never retry a write on timeout. Model calls require a separately authorized provider account, cost limit and host credentials. No tokens in files. Only then use --model.
