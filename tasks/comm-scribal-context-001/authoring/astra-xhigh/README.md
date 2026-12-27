# GPT-6.3 Astra xhigh

GPT-6.3 Astra xhigh failed one blind trial on `64fc9854` (reward 0). Alignment cost 21.5 over 81 signs (limit 13.77, largest passing half-step 13.5). Line B2 alone cost 7.5 with 13 submitted entries for 10 annotated signs. The scorer already allows the specified shifts of floating marks.

The model returned 79 entries. The two densest error clusters were B1 (cost 6.5) and B2 (7.5). Together they exceed the entire allowance. A2 and B3 aligned at zero cost. This pattern is consistent with difficulty distinguishing overlapping marks and nearby base letters. The output was well formed and graded without a timeout.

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
