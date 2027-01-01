#!/usr/bin/env python3
"""Offline coverage audit of VLE manifests and optional descriptive annotations."""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import statistics
import tomllib
from collections import Counter
from itertools import product
from pathlib import Path

from check_stats import CAP_ORDER, DOMAIN_ORDER, MOD_ORDER, REPO_ROOT

DATA = REPO_ROOT / "docs" / "coverage"
AS_OF = "2027-01-01T06:44:16+08:00"
MAIN = "8774b3bdb7cfeade33171a366e7fb8d278dba2f6"
STAGE = "ce61b112454e8edeb354f5011e05c5149359b10a"
PROJECT = "https://github.com/vision-last-exam/vision-last-exam"
DOMAINS = {pattern.removesuffix("-*"): name for name, pattern, _ in DOMAIN_ORDER}
VOCAB = json.loads((DATA / "vocabulary.json").read_text(encoding="utf-8"))
OFFICIAL = {"domain": list(DOMAINS.values()), "capability": CAP_ORDER, "modality": MOD_ORDER}
AXES = {**OFFICIAL, "primary": list(VOCAB["work"]), **{k: list(v) for k, v in VOCAB.items()}}
FACETS = "subject observation challenge reasoning space time interaction reference answer".split()
PROFILE_FIELDS = ["task_id", "summary_zh", "primary", "secondary", *FACETS]
ROSTER_FIELDS = "task_id origin pr head labels domain capability modality seconds stage_seconds".split()
REVIEW_STATES = ("documented", "partial", "unresolved")
REVIEW_BATCHES = {"initial": DATA / "reference_audit.csv", "followup": DATA / "reference_followup.csv"}
SCOPES = {
    "release": {"released", "both"},
    "stage": {"staged", "both"},
    "added": {"staged"},
    "ready": {"ready"},
    "draft": {"draft"},
    "open": {"ready", "draft"},
    "new-task": {"ready"},
    "v0.2-candidate": {"ready"},
    "union": {"released", "both", "staged", "ready"},
    "all": {"released", "both", "staged", "ready", "draft"},
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def csv_rows(path, fields):
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        require(reader.fieldnames == fields, f"{path}: expected fields {fields}")
        for row in reader:
            require(None not in row and None not in row.values(), f"{path}:{reader.line_num}: ragged row")
            key = row["task_id"]
            require(key and key not in seen, f"{path}:{reader.line_num}: missing or duplicate ID {key!r}")
            seen.add(key)
            yield row


def official(key, meta):
    prefix = key.split("-")[0]
    require(re.fullmatch(r"[a-z]+-[a-z0-9-]+-[0-9]{3}", key), f"Invalid ID {key!r}")
    require(prefix in DOMAINS and meta.get("domain") == DOMAINS[prefix], f"{key}: domain mismatch")
    for axis, choices in OFFICIAL.items():
        require(meta.get(axis) in choices, f"{key}: invalid {axis}")
    return {"task_id": key, **{axis: meta[axis] for axis in OFFICIAL}}


def duration(key, modality, value):
    if modality == "multi_image":
        require(value in ("", None), f"{key}: unexpected video duration")
        return None
    require(isinstance(value, (float, int, str)) and not isinstance(value, bool), f"{key}: missing duration")
    seconds = float(value)
    require(math.isfinite(seconds) and seconds > 0, f"{key}: invalid duration")
    return seconds


def tags(value, allowed, where):
    parts = value.split("|") if value else []
    require(len(parts) == len(set(parts)) and set(parts) <= set(allowed), f"{where}: bad tags {value!r}")
    return parts


def snapshot(folder=DATA):
    rows, prs = {}, set()
    for raw in csv_rows(folder / "roster.csv", ROSTER_FIELDS):
        key, origin = raw["task_id"], raw["origin"]
        row = official(key, raw)
        require(origin in SCOPES["all"], f"{key}: bad origin")
        pr, head = raw["pr"], raw["head"]
        labels = tags(raw["labels"], ["new-task", "v0.2-candidate"], key)
        if origin in SCOPES["open"]:
            require(re.fullmatch("[1-9][0-9]*", pr) and pr not in prs, f"{key}: invalid or duplicate PR")
            require(re.fullmatch("[0-9a-f]{40}", head), f"{key}: expected pinned PR head")
            if "v0.2-candidate" in labels:
                require(origin == "ready" and "new-task" in labels, f"{key}: inconsistent candidate")
            prs.add(pr)
        else:
            require(not (pr or labels or head), f"{key}: PR fields on a branch task")
            head = STAGE if origin == "staged" else MAIN
        if origin == "both":
            row["stage_seconds"] = duration(key, row["modality"], raw["stage_seconds"])
        else:
            require(not raw["stage_seconds"], f"{key}: unexpected stage override")
        row.update(origin=origin, pr=int(pr) if pr else None, head=head, labels=labels,
                   seconds=duration(key, row["modality"], raw["seconds"]))
        rows[key] = row
    require(rows, "Empty roster")
    return rows


def select(rows, scope):
    out = []
    for row in rows.values():
        if row["origin"] not in SCOPES[scope]:
            continue
        if scope in ("new-task", "v0.2-candidate") and scope not in row["labels"]:
            continue
        if scope == "stage" and row["origin"] == "both":
            row = dict(row, head=STAGE, seconds=row["stage_seconds"])
        out.append(row)
    return out


def manifest(directory):
    key = directory.name
    with (directory / "task.toml").open("rb") as f:
        data = tomllib.load(f)
    task = data.get("task")
    require(isinstance(task, dict) and task.get("name") == "vle/" + key, f"{key}: name mismatch")
    meta = data.get("metadata", {})
    require(isinstance(meta, dict), f"{key}: invalid metadata")
    row = official(key, meta)
    return dict(row, origin="local", head=None, pr=None, labels=[],
                seconds=duration(key, row["modality"], meta.get("video_duration_sec")))


def profiles(path):
    result = {}
    for row in csv_rows(path, PROFILE_FIELDS):
        key = row["task_id"]
        primary = row["primary"]
        require(primary in AXES["work"] or primary == "unknown", f"{key}: invalid primary")
        secondary = tags(row["secondary"], AXES["work"], key)
        require(primary not in secondary and not (primary == "unknown" and secondary), f"{key}: bad secondary")
        for axis in FACETS:
            parts = tags(row[axis], AXES[axis], f"{key}.{axis}") if row[axis] != "unknown" else []
            require(parts or row[axis] == "unknown", f"{key}.{axis}: use explicit unknown")
            require(axis != "interaction" or len(parts) <= 1, f"{key}: select one interaction policy")
        result[key] = row
    return result


def annotate(rows, notes, *, complete=False):
    require(not (notes.keys() - rows.keys()), f"Unmatched profiles: {sorted(notes.keys() - rows.keys())}")
    if complete:
        require(rows.keys() == notes.keys(), "Expected exactly one profile per task ID")
    blank = {k: "unknown" for k in ["primary", *FACETS]}
    for key, row in rows.items():
        row.update(notes.get(key, dict(blank, summary_zh="", secondary="")))
        row["work"] = "|".join(filter(None, (row["primary"], row["secondary"])))


def coordinates(row, axes):
    if any(row[axis] == "unknown" for axis in axes):
        return []
    return list(product(*(row[axis].split("|") for axis in axes)))


def coverage(rows, axes, candidate=None):
    """Each task counts once per occupied cell. Never expand unknown into possible values."""
    require(1 <= len(axes) <= 3 and len(set(axes)) == len(axes) and set(axes) <= AXES.keys(),
            "Choose one to three distinct axes: " + ", ".join(AXES))
    require(not {"primary", "work"} <= set(axes), "Choose primary or work, not both")
    counts, missing = Counter(), []
    for row in rows:
        cells = coordinates(row, axes)
        if not cells:
            missing.append(row["task_id"])
        counts.update(cells)
    size = math.prod(len(AXES[a]) for a in axes)
    result = {
        "axes": list(axes), "tasks": len(rows), "known": len(rows) - len(missing),
        "unknown_ids": sorted(missing), "possible": size, "occupied": len(counts),
        "empty": size - len(counts), "singletons": sum(x == 1 for x in counts.values()),
        "cells": [{"values": list(cell), "tasks": n} for cell, n in sorted(counts.items())],
    }
    if candidate:
        key = candidate["task_id"]
        require(all(x["task_id"] != key for x in rows), f"{key} is already in scope")
        cells = coordinates(candidate, axes)
        result["addition"] = {
            "task_id": key, "known": bool(cells),
            "new_cells": [list(c) for c in cells if not counts[c]],
            "previously_singleton": [list(c) for c in cells if counts[c] == 1],
            "prior_support": [{"values": list(c), "tasks": counts[c]} for c in cells],
        }
    return result


def markdown(report):
    r = report
    lines = [
        f"## VLE coverage · {r['scope']}" + "".join(f" · {v}" for v in r["filters"]),
        "",
        f"{r['tasks']} tasks, {r['known']} with all selected axes specified. "
        f"{r['occupied']} of {r['possible']} combinations observed, {r['singletons']} with one task.",
        "A task can support multiple cells. Empty combinations are not quotas.",
        "",
        "| " + " | ".join(r["axes"]) + " | Tasks |",
        "| " + "--- | " * len(r["axes"]) + "---: |",
    ]
    for item in r["cells"]:
        lines.append("| " + " | ".join(item["values"]) + f" | {item['tasks']} |")
    if "addition" in r:
        a = r["addition"]
        lines += ["", f"### Adding {a['task_id']}", ""]
        if a["known"]:
            lines.append(f"New combinations {len(a['new_cells'])} · Singletons reinforced {len(a['previously_singleton'])}")
            for cell in a["prior_support"]:
                lines.append(f"- {' / '.join(cell['values'])} — {cell['tasks']} prior tasks")
        else:
            lines.append("Missing annotation for at least one selected axis. Increment unknown.")
    return "\n".join(lines)


def review_references(rows, batches=REVIEW_BATCHES):
    """Each snapshot ID needs one review tied to its own revision, including known types."""
    seen = set()
    fields = ["task_id", "status", "note", "evidence"]
    entries = ((batch, entry) for batch, path in batches.items() for entry in csv_rows(path, fields))
    for batch, entry in entries:
        key, status = entry["task_id"], entry["status"]
        require(key in rows and status in REVIEW_STATES, f"{key}: unknown task or review status")
        require(key not in seen, f"{key}: duplicate reference review across batches")
        row = rows[key]
        require((row["reference"] == "unknown") == (status == "unresolved"),
                f"{key}: reference and status disagree")
        note = entry["note"]
        require(note.strip() and not any(c in note for c in "|\r\n<>"), f"{key}: invalid evidence note")
        links = {}
        for source in entry["evidence"].split("|"):
            if re.fullmatch(r"(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+(?:\.[A-Za-z0-9]+)?(?:#L[1-9][0-9]*)?", source):
                url = f"{PROJECT}/blob/{row['head']}/tasks/{key}/{source}"
            else:
                require(re.fullmatch(r"https://[a-zA-Z0-9.-]+/[a-zA-Z0-9_./?=&+#-]+", source),
                        f"{key}: invalid evidence link")
                url = source
            label = source.split("/")[2] if source.startswith("https://") else source
            require(label not in links, f"{key}: duplicate evidence label")
            links[label] = url
        require(any(not source.startswith("https:") for source in entry["evidence"].split("|")),
                f"{key}: include evidence from the pinned task")
        row["review"] = {"batch": batch, "status": status, "note": note, "links": links}
        seen.add(key)
    missing = set(rows) - seen
    require(not missing, f"Missing reference reviews: {sorted(missing)}")


def reviewed_snapshot():
    rows = snapshot()
    annotate(rows, profiles(DATA / "profiles.csv"), complete=True)
    review_references(rows)
    return rows


def review_tables(rows):
    reviewed = list(rows.values())
    result = [
        "", "## Reference audit", "",
        f"All {len(reviewed)} snapshot IDs were checked once across two batches. "
        "The [initial batch](reference_audit.csv) covered the missing sources. "
        "The [follow-up](reference_followup.csv) rechecked the existing tags. "
        "Task links use the reviewed revision, "
        "including the release revision for IDs shared with staging. External pages may change.",
        "",
        "Documented identifies a source and its role. Partial records only the supported part. "
        "Unresolved means the source of the answer remains unknown. The reference totals above "
        "include partial tags. No status certifies correctness or independent human validation.",
        "",
        "| Reviewed subset | Documented | Partial | Unresolved |",
        "| --- | ---: | ---: | ---: |",
    ]
    for batch in REVIEW_BATCHES:
        result += [f"| **{batch}** | | | |"]
        for scope in ("release", "added", "ready", "draft", "all"):
            counts = Counter(r["review"]["status"] for r in select(rows, scope)
                             if r["review"]["batch"] == batch)
            result.append(f"| {scope} | " + " | ".join(str(counts[s]) for s in REVIEW_STATES) + " |")
    counts = Counter(r["review"]["status"] for r in reviewed)
    result.append("| **Both batches** | " + " | ".join(str(counts[s]) for s in REVIEW_STATES) + " |")
    for status in reversed(REVIEW_STATES):
        result += ["", f"### {status.title()}", "", "| Task | Batch | Source type | Finding and limits | Evidence |",
                   "| --- | --- | --- | --- | --- |"]
        for r in reviewed:
            review = r["review"]
            if review["status"] != status:
                continue
            key = r["task_id"]
            links = " · ".join(f"[{name}]({url})" for name, url in review["links"].items())
            result.append(f"| `{key}` | {review['batch']} | {r['reference'].replace('|', ', ')} | {review['note']} | {links} |")
    return result


def snapshot_report():
    rows = reviewed_snapshot()
    groups = {scope: select(rows, scope) for scope in SCOPES}
    text = [
        "# Task coverage snapshot",
        "",
        f"Recorded {AS_OF}. Regenerate with `python3 scripts/task_coverage.py --report`.",
        f"[Release]({PROJECT}/tree/{MAIN}/tasks) · [Staging]({PROJECT}/tree/{STAGE}/tasks) · "
        "[Counting rules and limitations](README.md) · [Task index](roster.csv) · [Analyst labels](profiles.csv) · "
        "[Reference audit](#reference-audit)",
        "",
        "## Distinct task IDs and observed official combinations",
        "",
        "Scopes overlap. Only the release describes the published benchmark. "
        "Each combination counts once even when several tasks share it.",
        "",
        "| Scope | IDs | Domain × capability | With modality | Singleton triples | Unknown reference type |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for name, group in groups.items():
        pairs = coverage(group, ["domain", "capability"])
        triples = coverage(group, list(OFFICIAL))
        missing = sum(row["reference"] == "unknown" for row in group)
        text.append(f"| {name} | {len(group)} | {pairs['occupied']}/{pairs['possible']} | "
                    f"{triples['occupied']}/{triples['possible']} | {triples['singletons']} | {missing} |")
    release, ready = groups["release"], groups["ready"]
    modal = sum(max(Counter(r["capability"] for r in release if r["domain"] == d).values(), default=0)
                for d in DOMAINS.values())
    capacity = [r for r in release if r["capability"] == CAP_ORDER[1]]
    art_games = sum(r["domain"] in (DOMAINS["art"], DOMAINS["game"]) for r in capacity)
    clips = [r["seconds"] for r in release if r["seconds"] is not None]
    matches = [r for r in ready if r["primary"] == "match"]
    text += [
        "", "## How the axes change the picture", "",
        f"- One most frequent capability per domain accounts for {modal}/{len(release)} released tasks "
        "(choose one in a tie). This describes concentration within this sample.",
        f"- Games and arts account for {art_games}/{len(capacity)} released Hyper-Capacity tasks.",
        f"- {sum(t <= 60 for t in clips)}/{len(clips)} released video manifests specify at most 60 seconds "
        f"(median {statistics.median(clips):g} s). Configured duration need not equal the real observation span.",
        f"- Matching is primary in {len(matches)}/{len(ready)} open non-drafts across "
        f"{len({r['domain'] for r in matches})} domains. Shared work alone does not establish duplication.",
        "", "## Primary work", "",
        "One provisional label per task. Each column sums to its own scope size.", "",
        "| Operation | " + " | ".join(groups) + " |",
        "| --- | " + "---: | " * (len(groups) - 1) + "---: |",
    ]
    for work in AXES["primary"]:
        counts = [sum(r["primary"] == work for r in g) for g in groups.values()]
        text.append(f"| {work} | " + " | ".join(map(str, counts)) + " |")
    text += [
        "", "## Additional facets", "",
        "Cells show distinct tasks carrying each tag. Tags can overlap. "
        "Unknown means the audit left the field unresolved.", "",
        "| Axis | Tag | Release | Staging | Open non-draft | All incl. drafts |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for axis in FACETS:
        for tag in [*AXES[axis], "unknown"]:
            counts = [sum(tag in r[axis].split("|") for r in groups[k]) for k in ("release", "stage", "ready", "all")]
            if tag != "unknown" or any(counts):
                text.append(f"| {axis} | {tag} | " + " | ".join(map(str, counts)) + " |")
    return "\n".join(text + review_tables(rows))


def run(args):
    require(args.axes != "", "Specify at least one axis")
    require(args.add != "", "Specify a candidate ID")
    if args.report:
        require(not any((args.tasks, args.profiles, args.scope, args.axes, args.where, args.review, args.batch,
                         args.add, args.add_dir,
                         args.add_profile, args.format != "markdown")), "--report takes no other options")
        return snapshot_report()
    if args.tasks:
        require(not (args.scope or args.review or args.batch), "Omit --scope, --review and --batch with --tasks")
        rows = {p.parent.name: manifest(p.parent) for p in sorted(args.tasks.glob("*/task.toml"))}
        require(rows, "No local task manifests found")
        annotate(rows, profiles(args.profiles) if args.profiles else {})
        scope, group = "local", list(rows.values())
    else:
        require(not args.profiles, "Use --profiles with --tasks")
        rows = reviewed_snapshot()
        scope = args.scope or "release"
        group = select(rows, scope)

    candidate = None
    if args.add_dir:
        candidate = manifest(args.add_dir)
        key = candidate["task_id"]
        require(key not in rows, f"{key} already exists, use a distinct task ID")
        annotate({key: candidate}, profiles(args.add_profile) if args.add_profile else {},
                 complete=args.add_profile is not None)
    else:
        require(not args.add_profile, "--add-profile requires --add-dir")
        if args.add:
            require(args.add in rows, f"Unknown candidate ID {args.add}")
            candidate = rows[args.add]
            require(candidate not in group, f"{args.add} is already in scope")

    for expression in args.where:
        field, sep, value = expression.partition("=")
        require(field in AXES and sep and value in AXES[field] + ["unknown"], f"Invalid filter {expression!r}")
        group = [row for row in group if value in row[field].split("|")]
        require(not candidate or value in candidate[field].split("|"), "Candidate outside filter")

    filters = list(args.where)
    if args.review or args.batch:
        require(candidate is None, "Omit additions when filtering the historical review")
        if args.batch:
            group = [r for r in group if r["review"]["batch"] == args.batch]
            filters.append(f"batch={args.batch}")
        if args.review:
            group = [r for r in group if args.review in ("audited", r["review"]["status"])]
            filters.append(f"review={args.review}")

    if args.format == "html":
        require(not candidate and not args.axes, "For HTML, select axes in the browser and omit additions")
        # Keep membership rules on the Python side, including the 93 shared IDs.
        scopes = {scope: [r["task_id"] for r in group]}
        if scope == "all":
            keys = set(scopes["all"])
            scopes = {name: [r["task_id"] for r in select(rows, name) if r["task_id"] in keys] for name in SCOPES}
        payload = dict(rows=group, scope=scope, scopes=scopes, axes=AXES, vocabulary=VOCAB, project=PROJECT, stage=STAGE,
                       filters=filters, as_of=None if args.tasks else AS_OF)
        template = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
        return template.replace("__DATA__", json.dumps(payload).replace("<", r"\u003c"))

    report = coverage(group, (args.axes or "domain,capability,modality").split(","), candidate)
    report.update(scope=scope, filters=filters, as_of=None if args.tasks else AS_OF)
    if args.review or args.batch:
        report["reviews"] = {r["task_id"]: r["review"] for r in group}
    if args.format == "json":
        return json.dumps(report, ensure_ascii=False, indent=2)
    return markdown(report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", action="store_true", help="Rebuild the complete snapshot tables")
    parser.add_argument("--scope", choices=SCOPES, help="Snapshot subset (default release)")
    parser.add_argument("--batch", choices=REVIEW_BATCHES, help="Restrict the snapshot to one review batch")
    parser.add_argument("--review", choices=("audited", *REVIEW_STATES),
                        help="Restrict a snapshot scope to the reference audit or one of its statuses")
    parser.add_argument("--tasks", type=Path, help="Read local */task.toml files instead")
    parser.add_argument("--profiles", type=Path, help="Optional local annotation CSV")
    parser.add_argument("--axes", help="1-3 comma-separated axes (default domain,capability,modality)")
    parser.add_argument("--where", action="append", default=[], metavar="AXIS=VALUE", help="Repeat to intersect")
    parser.add_argument("--format", choices=["markdown", "json", "html"], default="markdown")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--add", metavar="ID", help="Measure gain from a snapshot ID outside this scope")
    group.add_argument("--add-dir", type=Path, help="Measure gain from a new local task directory")
    parser.add_argument("--add-profile", type=Path, help="One-row CSV for --add-dir")
    args = parser.parse_args()
    try:
        print(run(args))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
