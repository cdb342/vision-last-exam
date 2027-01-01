# Exploring VLE task coverage

[中文说明](README_zh.md) · [Snapshot results](RESULTS.md) · [Manifest index](roster.csv) · [Task profiles](profiles.csv) · [Tag definitions](vocabulary.json)

Use this optional audit to find related tasks and ask what a proposal would add. The existing domain, capability and modality remain authoritative. No new manifest fields, grading rules, admission checks or reviewer assignments are involved.

## Try it

Run from the repository root with Python 3.11+ and the standard library. No media, model, credentials or network access are needed.

```sh
python3 scripts/task_coverage.py --scope all --format html > coverage.html
python3 scripts/task_coverage.py --scope ready --where primary=match --axes domain
python3 scripts/task_coverage.py --axes primary,answer --format json
python3 scripts/task_coverage.py --tasks tasks
```

Open `coverage.html` in a browser. Pick a scope and two axes, filter by a third and click a cell. Search the resulting list by ID, Chinese summary or PR number. Expand a row for all tags. Only following a source link goes online. Generating HTML with `--scope all` enables the scope switcher. Other scopes produce focused pages.

For Markdown or JSON, choose one to three distinct axes with `--axes`. The default is the release by `domain,capability,modality`. Repeat `--where` to intersect filters, quoting values containing spaces, e.g. `--where 'capability=II. Hyper-Capacity'`. Use `--where reference=unknown` to audit unresolved records.

## What is being counted?

The [2027-01-01 snapshot](RESULTS.md) counts distinct task IDs. Only **release** describes the published benchmark. The others describe a branch or proposals as observed at the snapshot time. They can overlap.

| Scope | IDs | Selection |
| --- | ---: | --- |
| `release` | 122 | Frozen v0.1 registry on main |
| `stage` | 131 | v0.2-candidates branch, 93 shared with release |
| `added` | 38 | Stage only |
| `ready` / `draft` | 182 / 20 | Open task PRs, split by draft status |
| `open` | 202 | All open task PRs in the snapshot |
| `new-task` / `v0.2-candidate` | 181 / 5 | Label subsets of ready |
| `union` | 342 | Release, stage and ready, deduplicated |
| `all` | 362 | Union plus drafts |

We selected open PRs with the `new-task` label or a title beginning with `[Task]` (case insensitive), checking for a single task directory and reading its manifest at the recorded head. This includes #678 without the label. Status and labels apply only at capture time. A non-draft can still be on hold. The selection can miss mistitled and unlabeled proposals.

[roster.csv](roster.csv) records origin, PR number and head, the two relevant labels, exact official fields and configured video seconds. Release and stage revisions are linked in [the report](RESULTS.md). For `both`, the three official fields agree. Combined views use the release version. The stage view uses the branch revision and `stage_seconds` but reuses the same provisional profile. Recheck the source for changes to individual prompts. Different IDs can still reuse material or mechanics.

## Assigning a profile

The profiles are a first pass by OpenAI Codex using task descriptions, instructions, declared reward rules and available public provenance statements. They have no independent human agreement estimate. They are separate from benchmark metadata and from the answer keys. The Chinese summaries are short descriptions for lookup.

| Axis | Question to ask |
| --- | --- |
| `domain`, `capability`, `modality` | What does the manifest declare? Values come from [check_stats.py](../../scripts/check_stats.py). |
| `primary` | What main result must the solver deliver? Choose one of the ten operations. |
| `work` | Which operations contribute? Includes primary and recorded secondary operations. |
| `subject` | Which application areas does the task involve? |
| `observation` | What kind of evidence is supplied, such as microscopy, depth or audio? |
| `challenge` | What makes the observation difficult, such as occlusion or low contrast? |
| `reasoning` | Which reasoning steps are plausible, such as geometry or identity tracking? |
| `space`, `time` | What scale is relevant? Does the answer depend on chronology or separate visits? |
| `interaction` | Is evidence fixed, available on request or influenced by solver actions? |
| `reference` | What source for the reference answer can be identified from the material reviewed? |
| `answer` | What does the stated scoring contract accept? |

Use the [vocabulary](vocabulary.json) for all codes. Choose the primary operation from the requested output. For instance, matching marks across two views to estimate a distance is primarily `measure`, with `match` as secondary. A recovered past trajectory is `track`, predicting beyond the cutoff is `forecast`. Reserve `identify_bounds` for tasks asking what can be determined or which hypotheses remain compatible. A tolerance alone does not qualify. Selecting an action from fixed material can be `decide` with `fixed` interaction.

Distinguish the reference source from the answer policy. A curated annotation can be scored exactly or with a tolerance. Accepting any equivalent answer (`alternatives`) differs from requiring the full collection (`set`). Multiple rules may apply. The audit does not validate ground truth, prove uniqueness or infer what a model actually did.

## Checking reference provenance

[Per-task evidence and links](RESULTS.md#reference-audit) · [Initial profiles](https://github.com/cdb342/vision-last-exam/blob/d528b8a561dda9b3d1ccdd216c59d84dc7fea9af/docs/coverage/profiles.csv)

All 362 snapshot IDs have a review. The initial 90 lacked source tags. The follow-up checked the other 272 against the pinned tasks, grading rules, source notes and available upstream records. For IDs shared with staging the evidence stays pinned to the release. A documented source can be a contributor's direct observation. It does not imply independent replication, expert review, a unique solution or an accepted submission.

| Batch | IDs | Documented | Partial | Unresolved |
| --- | ---: | ---: | ---: | ---: |
| [Initial](reference_audit.csv) | 90 | 42 | 24 | 24 |
| [Follow-up](reference_followup.csv) | 272 | 238 | 24 | 10 |
| **Distinct tasks** | **362** | **280** | **48** | **34** |

The first batch changed 66 source tags. Compared with the [90-task review revision](https://github.com/cdb342/vision-last-exam/blob/32d090f6d49b27d196feaa742b42c5d3fc3e5e7d/docs/coverage/profiles.csv), the follow-up expands 107 profiles, revises or removes types on 23 and resets 10 to `unknown`. The remaining 132 keep their source types. Only the `reference` field changes. Both batches have a review note and at least one pinned task link for every ID.

Choose tags for the evidence that sets the answer. For example, calibrated camera positions plus a distance calculation support `measurement|derivation`. A virtual camera over a real terrain map can still have a pose set entirely by `construction`. The same transcription in two file formats counts as one underlying annotation. Separate judgments about shortcuts, difficulty and task removal from source identification.

| Status | IDs | Meaning |
| --- | ---: | --- |
| `documented` | 280 | Evidence identifies the source and how it relates to the scored answer. The degree of independent checking varies by row. |
| `partial` | 48 | A component or source type is identifiable. The note records a missing alignment, disputed assumption or other limit. Only supported types are tagged. |
| `unresolved` | 34 | A source video, stored answer or oracle alone cannot establish the labeling method. The reference stays `unknown`. |

In the HTML viewer combine **Audit batch** with **Reference audit** and expand a task’s reference row. Use the following commands for the complete audit and for the cases needing stronger evidence. JSON includes notes and links when a review filter is selected. The snapshot scope still defaults to `release`.

```sh
python3 scripts/task_coverage.py --scope all --review audited --axes reference --format json
python3 scripts/task_coverage.py --scope all --batch followup --review partial --axes primary
python3 scripts/task_coverage.py --scope all --review unresolved --axes domain
```

The default reference counts include supported types from partial rows. Use `--review documented` for the 280 with a documented source in the full snapshot. Restrict either status or all reviews to a batch with `--batch initial` or `--batch followup`. Review filters do not apply to local tasks or candidate additions.

**How to reproduce spot checks**

- For the English and French addresses and the Mandarin news report, compare the reference transcript with the linked public text. Use NFC, case folding and alphanumeric characters only. The entire normalized reference must occur contiguously. A match establishes textual agreement, without identifying the compiler’s transcription process.
- For the GPS photographs, resolve each stored file title through Wikimedia Commons page coordinates. Compare latitude and longitude separately. For acoustic distance and hydraulic ratios, use the onset pairs and speed constant, or the Froude values and the equation in the prompt.
- For T-LESS, join the selected test scenes and frame IDs to `scene_gt.json` from `tless_test_primesense_all.zip`. Count every annotated instance by object ID and apply `raw_to_part` in each view. Compare each view to its bin separately. Summing across views would count the same inventory three times.
- For the Arabic index, read the two pinned RASAM PAGE XML main zones in order. Apply the task’s normalization and substring test to each of 28 queries against 70 lines. Check the fragment register separately against the layout. For the historical-writer grouping, partition the folios by the recorded writer ID and compare unordered groups.
- For the PCB task, compare each board's dimensions, class and sorted bounding boxes to the linked validation JSON. All 24 boxes resolve to six unique entries. For cardiac MRI, join the ten cases to the linked test CSV by source ID and compare pathology, both frame numbers and both ejection fractions within rounding precision.
- For xBD, group the post-disaster polygons by file stem and damage grade. All twelve groups contain at least two candidate buildings across five tiles. A matching grade alone does not identify a building.
- For camera revisits, minimize the Euclidean norm over each of the ten groups of stored offsets (88 vectors). This checks the retained candidates only. Replay the 34 blank moves from the recorded sliding-puzzle grid. For the two heart-rate tasks average each window's display readings and round to one decimal place (54 and 30 readings).
- For BoilingBench, use the linked thermal array. At the stated frame rate 180 source frames span about 3,551 sensor samples. Compare the sliding means of `surface_temperature_C`, `thermocouple_1_C` and `heat_flux_W_cm2` to the stored triples rounded to two decimals. All six have matching windows. Matching start times are nonunique.
- For the tool-wear study, map the 22 manifest labels to the task vocabulary before comparison. For the six basketball shots, apply the builder's seeded shuffle to the annotation rows before matching them to shot IDs.

The application is offline. Evidence links can point to answer-bearing reviewer material. Keep this audit outside solver inputs. When correcting a reference, edit [profiles.csv](profiles.csv) and the matching batch CSV together. In the batch file, separate evidence paths with `|`. Task-relative paths resolve against the reviewed commit. External references use HTTPS. Regenerate the report and review the pinned expectations in [the tests](../../scripts/test_task_coverage.py).

## Interpreting the counts

For each task, take the product of its tags on the selected axes. One ID contributes at most once to each cell. Tag counts can sum to more than the number of tasks. A combination describes co-occurrence within the same task. The tags need not refer to the same subquestion. Choose either `primary` or `work`.

- **Known** counts tasks with values for every selected axis. Missing IDs are listed in JSON under `unknown_ids` and excluded from cell counts.
- **Possible** multiplies the sizes of the selected vocabularies. **Occupied** counts observed cells. **Singletons** have exactly one task. JSON omits zero entries and reports their number as `empty`.
- Some combinations are infeasible or outside the benchmark's scope. No real-world sampling distribution is assumed. Empty cells are prompts for investigation. They do not imply quotas, task quality, independent examples, difficulty or a need to accept a proposal.

### What would a new task add?

```sh
python3 scripts/task_coverage.py --axes domain,primary --add ind-edge-forensics-001
python3 scripts/task_coverage.py --axes subject,primary,observation --add ind-edge-forensics-001
```

Against the release, four industrial tasks already have classification as their main operation. On the finer axes, this proposal adds one observed combination (manufacturing × classification × microscopy) and takes another from one to two tasks (inspection × classification × microscopy). These are two ways to inspect the same proposal. Neither determines its novelty or acceptance.

`--add` uses a snapshot ID outside the baseline. For an unlisted task use `--add-dir path/to/<task-id>` with an optional `--add-profile path/to/one-row.csv`. Filters apply to both the baseline and the proposal. Unknown proposal coordinates give an unknown increment. The baseline never changes.

## Local use and maintenance

- `--tasks tasks` reads local `*/task.toml` files. It does not reuse historical annotations by ID. Supply `--profiles path/to/profiles.csv` for a subset of those tasks. Missing profiles remain unknown. This reads coverage fields only. Keep using the existing task validator for submissions.
- Copy the [profile header](profiles.csv) exactly. Use unique IDs, one row per task, UTF-8 and `|` for multiple tags. `primary` and `interaction` take one value each. Leave `secondary` empty when none are recorded. Keep it distinct from primary. Use `unknown` alone for an unresolved axis. The summary may be empty.
- To reproduce the tables run `python3 scripts/task_coverage.py --report`. The checked-in CSVs are the inputs. No live GitHub state is consulted. Correct a profile with a link to the relevant instructions or scoring rule in the change description. Regenerate [RESULTS.md](RESULTS.md) and run `python3 scripts/test_task_coverage.py`.
- For a new survey, preserve this dated baseline, capture both branch revisions and open PR heads, check ID overlaps and variant prompts, and record changes to vocabulary or sampling. Compare like scopes and definitions. For consequential conclusions, have a second reader label a sample independently and resolve disagreements with source evidence.
