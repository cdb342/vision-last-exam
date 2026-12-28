# Local blind run

Harbor 0.31.0, one GPT-6.3 Astra xhigh attempt with no Harbor retries. Only the task prompt and the isolated solver container were available to the solver through a terminal and a PNG viewer. The container was disconnected before inference. Web search, host shell, memory, subagents and the normal user configuration were disabled. The reference answer and tests were withheld during inference. The adapter recorded the container network list, exit status and a digest per tool invocation. No private conversation or credentials are included.

The task was frozen before the oracle, nop and solver runs. All three had the same Harbor task digest. The files in this directory were added after testing. The SHA-256 values in tested-files.json cover the task before those additions. The local run is evidence for review. Official CI and reviewer decisions are separate.

From the task root in the verifier environment, create an empty output directory and run
`python3 -B tests/evaluate.py authoring/astra-xhigh/answer.json OUTPUT_DIRECTORY`.
Compare report.json and reward.txt there with this directory. The answer passed. This run does not establish a failure or an empirical pass rate.

The scoring entry point is tests/evaluate.py. The unused development helper tests/judge.py is retained only to preserve the exact tested file set. The comparison in distance-check.json uses the referenced exports, which are not independent field measurements.
