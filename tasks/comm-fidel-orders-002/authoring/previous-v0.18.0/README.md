# GPT-6.3 Astra xhigh · v0.18.0

All three planned trials finished and scored 0. Each used a new Harbor 0.31.0 Docker workspace with the task networks disconnected, web search disabled and no retries. The solver could use a terminal and inspect images. The solution, verifier, authoring material and other trials were unavailable during inference.

| Trial | Reward | Diagnostic | Specific errors (submitted → reference) | Evidence |
|---|---:|---|---|---|
| 1 | 0 | 34/216 digits wrong, 33 edits | A1 position 8 `4` → `5`, position 12 `1` → `4` | [Answer](./1/answer.json) · [Errors](./1/metrics.json) · [Run](./1/run.json) · [Score](./1/report.json) |
| 2 | 0 | 42/216 digits wrong, 41 edits | A1 position 3 `2` → `6`, position 8 `4` → `5` | [Answer](./2/answer.json) · [Errors](./2/metrics.json) · [Run](./2/run.json) · [Score](./2/report.json) |
| 3 | 0 | 42/216 digits wrong, 42 edits | A1 position 3 `2` → `6`, position 4 `4` → `6`, position 8 `7` → `5`, position 12 `6` → `4` | [Answer](./3/answer.json) · [Errors](./3/metrics.json) · [Run](./3/run.json) · [Score](./3/report.json) |

All 48 predicted line lengths were correct. The answers contain wrong order digits even on positions scored in both versions. The restored 17 positions account for 14, 13 and 11 positional mismatches respectively. The other 199 positions account for 20, 29 and 31.

As a sensitivity check, removing the same 17 positions from the new outputs and applying the old verifier yields 20, 29 and 31 edits. Only the first would pass. A positional mismatch counts unequal digits at the same index. Edit distance can be lower because it permits realignment. Both counts are diagnostic only.

[File hashes and Harbor digests](tested-files.json) identify the exact tested snapshot, recorded in Git as `fb13122d443242ce565903b60330e94a357daf41`. The subsequent evidence commit adds only reviewer files under `authoring/`. The full task digest may therefore differ. The prompt, inputs, solution and grader are byte-identical. Use the [v0.18.0 checkout](https://github.com/cdb342/vision-last-exam/tree/9df88e25bd86165562d9c45df9716d1015372b6d/tasks/comm-fidel-orders-002) to run the original replay script.
