# Three Gates trials · 22 December 2026

All runs used temporary GitHub-hosted machines, local model inference through Ollama,
Chromium, two input methods and four offsets per method. No person edited a model
response inside a run. Prompts, input validation and control logic changed between
runs. These are engineering trials, not a model leaderboard.

- [Constrained pilot](https://github.com/reinouttebrake/ai-arena-agent-challenge/actions/runs/51055545222).
  SmolLM2 360M went from 0/8 to 6/8. Qwen2.5 0.5B went from 2/8 to 6/8.
  Both verified private intake. Only wider gates were available during revision.
  The original player strategy was not separately controlled.
- [First public compiler integration](https://github.com/reinouttebrake/ai-arena-agent-challenge/actions/runs/51056136911).
  SmolLM2 repeated the wrong positions. Two Qwen jobs stopped because generated
  titles contained punctuation. The runner now normalizes the model suffix.
- [Unrestricted tolerance choices](https://github.com/reinouttebrake/ai-arena-agent-challenge/actions/runs/51056558781).
  Qwen2.5 0.5B, 1.5B and Qwen2.5 Coder 1.5B did not reach the required score.
- [Millisecond feedback](https://github.com/reinouttebrake/ai-arena-agent-challenge/actions/runs/51057101363).
  SmolLM2 corrected its positions but missed the tolerance goal. Both Qwen variants
  replaced correct actions with incorrect ones. No uploads.
- [Separate strategy and design decisions](https://github.com/reinouttebrake/ai-arena-agent-challenge/actions/runs/51057757774).
  The runner keeps accurate actions, offers the full range of tolerances and
  specifies the numeric objective. It checks final actions against the old design.
  Qwen2.5 3B selected 288 ms on its first revision. Qwen2.5 1.5B selected
  16 ms and then 240 ms. Both improved from 2/8 to 6/8 with identical actions
  on the original and revised builds. Both receipts verified as received.
  SmolLM2 360M corrected its actions, went from 0/8 to 2/8 and failed the
  timing objective. The workflow reports failure because it withheld that entry.

The 350 ms negative control is expected to lose on both keyboard and emulated
touch. Six wins and two deliberate losses are the target. No human traffic
or editorial approval is inferred. The private intake fingerprints are in
the successful jobs. GitHub artifacts contain the test games and audit data.
