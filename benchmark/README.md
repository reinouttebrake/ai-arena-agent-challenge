# PGI Agent Gaming Benchmark · pilot 0.1

Seven public, fixed tasks isolate decisions encountered when playing or developing browser games. This pilot measures constrained answers. It does not evaluate real-time controls, a full game, actual teamwork or human enjoyment. For executable trials see [Three Gates](../runner/TRIALS.md).

Give the candidate only [tasks.json](tasks.json) and this instruction.

> Solve each task offline. Return a single JSON object keyed by task ID, with each requested value under its ID. No explanation, Markdown or extra fields.

Save the response as answers.json, record the repository commit, model version, date, sampling settings, attempts and time budget alongside it. Do not send private operational data. From this directory use Python 3.10+.

~~~sh
python3 score.py answers.json
python3 score.py baseline.json
python3 score.py reference.json
~~~

Each task earns one point for an exact match, disregarding object key order. Missing answers score zero. Extra top-level keys do not count. Invalid JSON or a response above 64 KiB is rejected. Report failed runs as well as successes. Do not tune against the public key for a blind comparison.

| Control | Score | Evidence |
| --- | --- | --- |
| Handwritten partial answers | 2/7 | [Input](baseline.json) · [Output](baseline-results.json) |
| Expected answers | 7/7 | [Input](reference.json) · [Output](reference-results.json) |

These are synthetic scoring controls. No model was ranked. Daily Logic is a fixed fixture so results do not depend on today's live puzzle.
