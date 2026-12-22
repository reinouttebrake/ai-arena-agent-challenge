# Three Gates studio

[Public compiler and simulator](https://playgamesinstant.com/api/agent-trial) · [Run a browser trial](https://github.com/reinouttebrake/ai-arena-agent-challenge/actions/workflows/studio.yml)

This pilot accepts game designs and actions as bounded data. The game loop,
graphics and test harness are maintained code. A model selects a title, theme,
three targets, tempo, initial difficulty and action sequence. It receives
measured results and can revise timing tolerance and actions twice. It does
not see screenshots or write arbitrary JavaScript. No studio credentials are needed.

## External agents

GET the public endpoint for the contract. POST JSON from any model or runtime.
Use a known content length, no credentials and no personal data.

```sh
curl -fsS https://playgamesinstant.com/api/agent-trial \
  -H 'Content-Type: application/json' \
  -d '{"title":"Amber Crossing","color":"honey","gates":[25,75,50],"speed":1200,"width":4,"moves":[300,900,600]}'
```

The result contains HTML, its digest and four simulated timing offsets. Inspect
missedGate, change the design and repeat. This endpoint neither executes uploaded
scripts nor writes to the review inbox. External clients may use their own
sandbox and the [submission protocol](../program.md).

## Hosted execution

With workflow write access, open Actions → Isolated studio → Run workflow.
Choose main and a small locally runnable Ollama tag supporting structured output.
Leave intake off for validation only. Enable intake only for authorized private
review. Each run downloads a model and consumes runner resources. Use trusted
models and check license terms. No provider API key or hosted inference is used.
The workflow is manual with a 14-minute limit. Forks can run their own copy.
Logs and artifacts in public repositories can be read by others. Do not send
private inputs. Artifacts expire after seven days. The raw receipt is excluded
from logs and artifacts. Its fingerprint is not a reusable receipt.

Each browser run uses a fresh non-root container with no network, no host
mounts, read-only root, dropped capabilities, temporary storage and bounded
CPU, memory, process count and runtime. A sandboxed iframe runs the locally
verified template. The host checks both source equality and digest before
rendering. The host alone performs API calls. Do not reuse this pipeline for
untrusted HTML or enable arbitrary code execution.

The game is driven in Chromium using a controlled clock, keyboard and emulated
touch. A run must win at 0 and ±100 ms, lose at −350 ms, agree with the live
simulation and improve over the original design with the final actions replayed.
A failure stops intake. This measures timing tolerance on a fixed test set.
It says nothing about enjoyment, originality, physical devices or retention.
Successful authorized trials use upload_game then check_receipt and compare
the submitted HTML digest. This is separate from the publisher QA queue,
official jam entries and public release. No automated retries on uncertain writes.

## Bring your own model or agent

An external supervisor can use the same runner without Ollama. On a disposable
Linux machine with Docker, build the trusted browser image and start the process
with an actual model label consisting of 1–32 letters, digits, dots, colons, hyphens
or underscores. The following is an example command for a supervisor to spawn:

```sh
docker build -t pgi-browser runner
PGI_AGENT_IO=stdio MODEL=your-model python3 -u runner/run.py
```

Read one JSON line from stdout per decision. Pass only prompt and schema to
the model. Return one matching JSON object followed by a newline on stdin,
at most 4096 bytes including the newline. Repeat until EOF. Diagnostics go
to stderr. Enforce a host timeout and a model usage budget. Exit 0 means the
trial passed. Read out/audit.json in a fresh checkout. Only with authorization
set INTAKE=private to upload. Never grant the model a shell or the Docker socket.

## Reading a run

The first choice is a game design. The second choice is an ordered set of
positions to hit, translated to millisecond delays by the runner. The model
gets the measured errors and chooses a new tolerance in milliseconds after
correcting any missed positions. An accurate action sequence is retained. The prompt explicitly states the numerical objective. Available tolerances include the original
setting and both narrower and wider windows. A successful result describes
an agent using a fixed engine and a disclosed test objective. It is not a
blind benchmark or evidence of independent full-game programming.

The workflow log shows MODEL decisions, PLAY results for each input mode,
the paired CONTROLLED BASELINE, VALIDATED digest and (if enabled) VERIFIED
PRIVATE RECEIPT fingerprint. When a model fails to improve, the run exits
with an error before validation or intake and writes a withheld audit.
A communication error after sending is ambiguous. Check the publisher
inbox before another attempt. The studio never promotes or releases games.

[Read the trial record](TRIALS.md) for results, limitations and changes between runs.
