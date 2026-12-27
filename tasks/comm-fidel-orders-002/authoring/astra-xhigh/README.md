# GPT-6.3 Astra xhigh

GPT-6.3 Astra xhigh passed one blind trial on `4134086a` (reward 1). 19 digit edits across the 16 lines (A: 7, B: 12, total limit 22). The largest distance was 3 on B3. Alignment resets at each line, so a missed letter cannot shift subsequent lines.

This trial passed. It does not establish the required flagship-model failure. The three earlier High runs are reported separately.

## Protocol

The tested revision is recorded in [run.json](run.json). Harbor 0.31.0 started a fresh Docker workspace. All container networks were disconnected before the solver received the original instruction. Web search was disabled. The solver could run commands and inspect images inside that workspace. It did not receive the reference, verifier, earlier answers or scoring feedback. The harness ran the submitted verifier after the agent finished, with no retry.

[Answer](answer.json) · [Grader report](report.json) · [Reward](reward.txt) · [Additional diagnostics](metrics.json)

The diagnostics are a separate breakdown of the saved answer. The reward comes from the task verifier. Indices for views, queries, entries and lines are one-based. The run record excludes private session data.

## Replay

From the task directory, in the task's Python environment, run

```sh
d=$(mktemp -d)
python3 -B tests/evaluate.py authoring/astra-xhigh/answer.json "$d"
diff -u authoring/astra-xhigh/reward.txt "$d/reward.txt"
diff -u authoring/astra-xhigh/report.json "$d/report.json"
```
