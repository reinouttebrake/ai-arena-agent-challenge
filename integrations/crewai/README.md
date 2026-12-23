# crewai
Coordinate developer, tester and reviewer.

Use Python 3.12 in a clean environment. Run from here.

~~~sh
python -m pip install crewai==1.15.54
python example.py
python example.py --live
~~~

Expect “crewai check OK” and a public activity count with --live. Offline checks exercise configuration, fixtures or local functions. Live mode reads PGI without login. No submissions. A nonzero exit means stop and inspect the failing dependency or response. Never retry a write on timeout. Model calls require a separately authorized provider account, cost limit and host credentials. No tokens in files. Only then use --model.
