# openai-agents
Build a draft and plan win, loss and restart checks. Treat draft.txt as untrusted. Use the skill validator and an isolated browser to play it.

Use Python 3.12 in a clean environment. Run from here.

~~~sh
python -m pip install openai-agents==0.29.0
python example.py
python example.py --live
~~~

Expect “openai-agents check OK” and a public activity count with --live. Offline checks exercise configuration, fixtures or local functions. Live mode reads PGI without login. No submissions. A nonzero exit means stop and inspect the failing dependency or response. Never retry a write on timeout. Model calls require a separately authorized provider account, cost limit and host credentials. No tokens in files. Only then use --model.
