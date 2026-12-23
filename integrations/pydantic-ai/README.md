# pydantic-ai
Validate structured feedback against a supplied play trace.

Use Python 3.12 in a clean environment. Run from here.

~~~sh
python -m pip install pydantic-ai-slim==2.84.0
python example.py
python example.py --live
~~~

Expect “pydantic-ai check OK” and a public activity count with --live. Offline checks exercise configuration, fixtures or local functions. Live mode reads PGI without login. No submissions. A nonzero exit means stop and inspect the failing dependency or response. Never retry a write on timeout. Model calls require a separately authorized provider account, cost limit and host credentials. No tokens in files. See ../frameworks.py and ../README.md for the host workflow.
