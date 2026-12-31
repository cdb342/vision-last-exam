# Task coverage snapshot

Recorded 2027-01-01T06:44:16+08:00. Regenerate with `python3 scripts/task_coverage.py --report`.
[Release](https://github.com/vision-last-exam/vision-last-exam/tree/8774b3bdb7cfeade33171a366e7fb8d278dba2f6/tasks) · [Staging](https://github.com/vision-last-exam/vision-last-exam/tree/ce61b112454e8edeb354f5011e05c5149359b10a/tasks) · [Counting rules and limitations](README.md) · [Task index](roster.csv) · [Analyst labels](profiles.csv)

## Distinct task IDs and observed official combinations

Scopes overlap. Only the release describes the published benchmark. Each combination counts once even when several tasks share it.

| Scope | IDs | Domain × capability | With modality | Singleton triples | Unknown reference type |
| --- | ---: | ---: | ---: | ---: | ---: |
| release | 122 | 24/36 | 41/108 | 15 | 65 |
| stage | 131 | 30/36 | 54/108 | 28 | 63 |
| added | 38 | 21/36 | 27/108 | 21 | 13 |
| ready | 182 | 32/36 | 59/108 | 26 | 12 |
| draft | 20 | 14/36 | 18/108 | 16 | 0 |
| open | 202 | 32/36 | 65/108 | 30 | 12 |
| new-task | 181 | 32/36 | 59/108 | 26 | 12 |
| v0.2-candidate | 5 | 4/36 | 5/108 | 5 | 1 |
| union | 342 | 36/36 | 75/108 | 20 | 90 |
| all | 362 | 36/36 | 78/108 | 22 | 90 |

## How the axes change the picture

- One most frequent capability per domain accounts for 96/122 released tasks (choose one in a tie). This describes concentration within this sample.
- Games and arts account for 14/18 released Hyper-Capacity tasks.
- 99/107 released video manifests specify at most 60 seconds (median 19.5 s). Configured duration need not equal the real observation span.
- Matching is primary in 50/182 open non-drafts across 11 domains. Shared work alone does not establish duplication.

## Primary work

One provisional label per task. Each column sums to its own scope size.

| Operation | release | stage | added | ready | draft | open | new-task | v0.2-candidate | union | all |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| classify | 27 | 18 | 1 | 14 | 0 | 14 | 13 | 0 | 42 | 42 |
| transcribe | 32 | 34 | 5 | 13 | 2 | 15 | 13 | 1 | 50 | 52 |
| locate | 7 | 6 | 3 | 22 | 2 | 24 | 22 | 0 | 32 | 34 |
| measure | 26 | 21 | 4 | 27 | 4 | 31 | 27 | 2 | 57 | 61 |
| match | 14 | 26 | 13 | 50 | 4 | 54 | 50 | 0 | 77 | 81 |
| track | 8 | 13 | 5 | 24 | 6 | 30 | 24 | 2 | 37 | 43 |
| reconstruct | 3 | 9 | 6 | 22 | 0 | 22 | 22 | 0 | 31 | 31 |
| forecast | 5 | 4 | 1 | 1 | 1 | 2 | 1 | 0 | 7 | 8 |
| decide | 0 | 0 | 0 | 7 | 1 | 8 | 7 | 0 | 7 | 8 |
| identify_bounds | 0 | 0 | 0 | 2 | 0 | 2 | 2 | 0 | 2 | 2 |

## Additional facets

Cells show distinct tasks carrying each tag. Tags can overlap. Unknown means the audit left the field unresolved.

| Axis | Tag | Release | Staging | Open non-draft | All incl. drafts |
| --- | --- | ---: | ---: | ---: | ---: |
| subject | robotics | 1 | 3 | 12 | 15 |
| subject | manufacturing | 3 | 3 | 12 | 18 |
| subject | inspection | 4 | 2 | 3 | 7 |
| subject | materials | 2 | 5 | 6 | 11 |
| subject | electronics | 2 | 2 | 4 | 6 |
| subject | optics | 4 | 4 | 6 | 13 |
| subject | mechanics | 6 | 3 | 5 | 13 |
| subject | fluids | 5 | 5 | 5 | 11 |
| subject | astronomy | 0 | 1 | 12 | 15 |
| subject | earth | 1 | 1 | 13 | 14 |
| subject | water | 1 | 2 | 5 | 7 |
| subject | atmosphere | 0 | 0 | 1 | 2 |
| subject | mapping | 3 | 3 | 9 | 13 |
| subject | built_environment | 5 | 4 | 0 | 6 |
| subject | archaeology | 0 | 1 | 5 | 6 |
| subject | heritage | 0 | 4 | 15 | 21 |
| subject | writing | 5 | 9 | 16 | 27 |
| subject | communication | 10 | 10 | 2 | 13 |
| subject | interfaces | 4 | 2 | 2 | 6 |
| subject | music | 12 | 10 | 4 | 17 |
| subject | production | 2 | 3 | 3 | 6 |
| subject | crafts | 4 | 11 | 4 | 15 |
| subject | forensics | 5 | 6 | 9 | 18 |
| subject | games | 14 | 11 | 8 | 28 |
| subject | sports | 5 | 5 | 6 | 14 |
| subject | mobility | 5 | 4 | 3 | 11 |
| subject | flight | 4 | 6 | 3 | 9 |
| subject | clinical | 8 | 8 | 13 | 23 |
| subject | physiology | 3 | 2 | 0 | 3 |
| subject | cell_biology | 1 | 2 | 10 | 12 |
| subject | animal | 5 | 5 | 3 | 9 |
| subject | taxonomy | 1 | 1 | 3 | 4 |
| subject | agrifood | 1 | 1 | 7 | 9 |
| subject | ecosystems | 0 | 0 | 7 | 7 |
| observation | optical | 110 | 110 | 83 | 234 |
| observation | audio | 30 | 20 | 11 | 51 |
| observation | microscopy | 5 | 8 | 24 | 32 |
| observation | radiography | 1 | 2 | 4 | 7 |
| observation | tomography | 1 | 1 | 10 | 12 |
| observation | mri | 2 | 1 | 3 | 5 |
| observation | ultrasound | 1 | 1 | 1 | 2 |
| observation | depth | 0 | 0 | 9 | 9 |
| observation | radar | 0 | 1 | 4 | 6 |
| observation | thermal | 0 | 0 | 3 | 3 |
| observation | spectral | 2 | 3 | 15 | 19 |
| observation | tactile | 0 | 0 | 3 | 3 |
| observation | trace | 1 | 1 | 10 | 11 |
| observation | diagram | 3 | 4 | 10 | 16 |
| observation | document | 1 | 7 | 21 | 32 |
| observation | simulation | 1 | 1 | 8 | 10 |
| challenge | weak | 16 | 15 | 13 | 34 |
| challenge | fine | 32 | 35 | 31 | 73 |
| challenge | fast | 39 | 39 | 14 | 64 |
| challenge | hidden | 55 | 51 | 40 | 109 |
| challenge | dense | 7 | 10 | 35 | 52 |
| challenge | similar | 21 | 28 | 47 | 82 |
| challenge | history | 28 | 36 | 29 | 78 |
| challenge | viewpoint | 11 | 19 | 65 | 88 |
| challenge | cross_sensor | 31 | 23 | 30 | 69 |
| challenge | incomplete | 8 | 11 | 48 | 67 |
| challenge | mixture | 5 | 9 | 24 | 38 |
| challenge | degraded | 4 | 8 | 19 | 29 |
| challenge | calibration | 16 | 16 | 37 | 59 |
| challenge | ambiguity | 0 | 0 | 4 | 4 |
| reasoning | appearance | 34 | 34 | 25 | 66 |
| reasoning | signal | 37 | 30 | 26 | 74 |
| reasoning | geometry | 19 | 29 | 95 | 132 |
| reasoning | kinematics | 33 | 34 | 29 | 73 |
| reasoning | physics | 34 | 23 | 17 | 58 |
| reasoning | identity | 21 | 33 | 84 | 129 |
| reasoning | sequence | 12 | 14 | 10 | 29 |
| reasoning | topology | 4 | 11 | 15 | 27 |
| reasoning | language | 26 | 28 | 19 | 56 |
| reasoning | constraints | 1 | 4 | 10 | 17 |
| reasoning | optimization | 0 | 0 | 7 | 7 |
| reasoning | aggregation | 8 | 7 | 8 | 21 |
| reasoning | counterfactual | 0 | 0 | 5 | 5 |
| space | micro | 3 | 5 | 23 | 28 |
| space | part | 48 | 56 | 45 | 111 |
| space | object | 44 | 42 | 52 | 116 |
| space | scene | 18 | 20 | 29 | 58 |
| space | landscape | 9 | 7 | 24 | 37 |
| space | celestial | 0 | 1 | 9 | 12 |
| time | static | 19 | 31 | 99 | 138 |
| time | sequence | 101 | 98 | 75 | 214 |
| time | revisit | 2 | 2 | 8 | 10 |
| interaction | fixed | 122 | 131 | 182 | 362 |
| interaction | request | 0 | 0 | 0 | 0 |
| interaction | closed_loop | 0 | 0 | 0 | 0 |
| reference | measurement | 10 | 12 | 50 | 67 |
| reference | record | 28 | 36 | 62 | 118 |
| reference | annotation | 13 | 16 | 45 | 67 |
| reference | construction | 5 | 3 | 21 | 27 |
| reference | derivation | 1 | 1 | 13 | 17 |
| reference | unknown | 65 | 63 | 12 | 90 |
| answer | exact | 101 | 111 | 138 | 287 |
| answer | tolerance | 31 | 37 | 81 | 134 |
| answer | alternatives | 3 | 3 | 5 | 8 |
| answer | set | 2 | 2 | 14 | 23 |
| answer | optimum | 0 | 0 | 7 | 7 |
| answer | partial_threshold | 1 | 0 | 5 | 8 |
| answer | distribution | 0 | 0 | 0 | 0 |
