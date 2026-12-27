# GPT-6.3 Astra xhigh

GPT-6.3 Astra xhigh failed one blind trial on `eaadfc0f` (reward 0). 37/39 pairs met the span target (33 required). There were 0 availability errors and 10 endpoints below the 5-unit clearance minimum, including 10 outside the requested visible component. In view 1, component 5, point [178, 338] had squared clearance 0 (minimum 25).

Reprojecting the source meshes reproduced all 42 reference masks. In views 1–5, one mark for component 7 landed on adjacent solid 11 each time. Four marks for component 5 landed on solid 2, and one for component 4 landed on solid 1 (zero-based mesh IDs). The binding error was visible surface ownership despite sufficient span. The answer was valid and graded without a timeout.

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
