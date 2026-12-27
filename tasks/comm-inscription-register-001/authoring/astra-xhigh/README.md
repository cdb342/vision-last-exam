# GPT-6.3 Astra xhigh · v0.4.0

All three planned trials finished and scored 0. Each used a new Harbor 0.31.0 Docker workspace with the task networks disconnected, web search disabled and no retries. The solver could use a terminal and inspect images. The solution, verifier, authoring material and other trials were unavailable during inference.

| Trial | Reward | Diagnostic | Specific errors (submitted → reference) | Evidence |
|---|---:|---|---|---|
| 1 | 0 | 25/27 rows, letter errors | A2 `ΤΕΙ.Α.Σ` → `ΤΕΛ.Ο.Σ`, B6 `ΟΛ.Γ.ΟΥ` → `Α.ΓΙ.ΟΥ` | [Answer](./1/answer.json) · [Errors](./1/metrics.json) · [Run](./1/run.json) · [Score](./1/report.json) |
| 2 | 0 | 26/27 rows, grouping only | B1 `ΑΝ.ΕΓ.Ε.Ρ.Θ.Η` → `ΑΝΕ.Γ.Ε.Ρ.Θ.Η` | [Answer](./2/answer.json) · [Errors](./2/metrics.json) · [Run](./2/run.json) · [Score](./2/report.json) |
| 3 | 0 | 24/27 rows, letter errors | A3 `ΑΡ.Χ.ΕΙΝ` → `ΑΡ.Χ.ΗΝ`, B1 `ΑΝΗ.Γ.Ε.Ρ.Θ.Η` → `ΑΝΕ.Γ.Ε.Ρ.Θ.Η`, B6 `Α.Γ.ΟΥ` → `Α.ΓΙ.ΟΥ` | [Answer](./3/answer.json) · [Errors](./3/metrics.json) · [Run](./3/run.json) · [Score](./3/report.json) |

Trials 1 and 3 misread letters in B6, including the ligature ΓΙ. Trial 2 recovered the full letter sequence but moved Ε across the first B1 boundary. The linked diagnostics distinguish this single grouping error from letter substitutions and omissions.

All three new answers would pass the former 24-row cutoff. The score difference on these answers comes entirely from requiring all 27 complete rows.

[File hashes and Harbor digests](tested-files.json) identify the exact tested snapshot, recorded in Git as `9c8ad0996a59e9e76cfdc5ed77a00ed70ad820c4`. The subsequent evidence commit adds only reviewer files under `authoring/`. The full task digest may therefore differ. The prompt, inputs, solution and grader are byte-identical. Run `python3 -B authoring/replay.py` from the task directory to regrade the three answers and check all tested file hashes.
