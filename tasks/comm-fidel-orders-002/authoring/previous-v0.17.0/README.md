# Previous version 0.17.0 only

[Original task and verifier](https://github.com/cdb342/vision-last-exam/tree/17026f091217747ba468e65c0941ad4d2945fbea/tasks/comm-fidel-orders-002) · [Original verification and High results](https://github.com/cdb342/vision-last-exam/blob/17026f091217747ba468e65c0941ad4d2945fbea/tasks/comm-fidel-orders-002/authoring/verification.md) · [Initial xhigh report](https://github.com/cdb342/vision-last-exam/blob/17026f091217747ba468e65c0941ad4d2945fbea/tasks/comm-fidel-orders-002/authoring/astra-xhigh/README.md)

The previous revision retained 199 digits after 17 marked exclusions and allowed 22 single-digit edits. All 17 positions had been missed in at least one development answer. Those decisions preceded the old submitted-version trials.

- GPT-6.3 Astra High, 0/3 passed. Ordered diagnostics were 36, 30, 23 edits.
- GPT-6.3 Astra xhigh, 1/3 passed. Ordered diagnostics were 19, 27, 25 edits. The first trial passed and both subsequent trials failed.

The high/ directory preserves the original High answer files. Each xhigh/ subdirectory contains one submitted answer, its metrics, run metadata, verifier report and reward. These saved answers were verified with the previous grader. For reproduction use the linked historical checkout. No previous score counts toward the present three trials.
