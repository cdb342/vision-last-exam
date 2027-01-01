"""Regression tests for the optional task coverage audit. No media or network needed."""

import csv
import hashlib
import io
import json
import statistics
import sys
import tempfile
import unittest
from collections import Counter, defaultdict
from contextlib import redirect_stderr, redirect_stdout
from itertools import combinations
from pathlib import Path
from unittest.mock import patch

import task_coverage as tc
from check_stats import load_frozen_v01_registry


def cli(*args, error=False):
    out, err = io.StringIO(), io.StringIO()
    with patch.object(sys, "argv", ["task_coverage.py", *args]), redirect_stdout(out), redirect_stderr(err):
        if not error:
            tc.main()
            return out.getvalue()
        try:
            tc.main()
        except SystemExit as exc:
            if exc.code == 2 and not out.getvalue() and "error:" in err.getvalue():
                return err.getvalue()
        raise AssertionError(f"Expected argument error: {args}")


class SnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = tc.snapshot()
        tc.annotate(cls.rows, tc.profiles(tc.DATA / "profiles.csv"), complete=True)

    def test_frozen_registry_preserved_by_id(self):
        expected, _ = load_frozen_v01_registry()
        actual = {x["task_id"]: x for x in tc.select(self.rows, "release")}
        self.assertEqual(actual.keys(), expected.keys())
        for k, row in actual.items():
            self.assertEqual(row["head"], tc.MAIN)
            self.assertEqual([row[f] for f in tc.OFFICIAL], [expected[k][f] for f in tc.OFFICIAL])

    def test_scopes_and_staging_overlap(self):
        scopes = {k: {r["task_id"] for r in tc.select(self.rows, k)} for k in tc.SCOPES}
        self.assertEqual({k: len(ids) for k, ids in scopes.items()}, {
            "release": 122, "stage": 131, "added": 38, "ready": 182, "draft": 20, "open": 202,
            "new-task": 181, "v0.2-candidate": 5, "union": 342, "all": 362,
        })
        self.assertEqual(scopes["stage"] - scopes["release"], scopes["added"])
        self.assertEqual(len(scopes["release"] & scopes["stage"]), 93)
        self.assertEqual(scopes["union"], scopes["release"] | scopes["stage"] | scopes["ready"])
        self.assertEqual(scopes["all"] - scopes["union"], scopes["draft"])
        self.assertTrue(scopes["v0.2-candidate"] < scopes["new-task"])
        self.assertEqual([self.rows[k]["pr"] for k in scopes["ready"] - scopes["new-task"]], [678])

    def test_stage_uses_its_own_revision_and_duration(self):
        stage = {r["task_id"]: r for r in tc.select(self.rows, "stage")}
        self.assertEqual({x["head"] for x in stage.values()}, {tc.STAGE})
        key = "geo-blast-distance-001"
        self.assertEqual((self.rows[key]["seconds"], stage[key]["seconds"]), (64.5, 58.3))
        secs = [x["seconds"] for x in tc.select(self.rows, "release") if x["seconds"]]
        self.assertEqual((len(secs), statistics.median(secs), sum(s <= 60 for s in secs)), (107, 19.5, 99))

    def test_counts_from_the_original_analysis(self):
        release = tc.select(self.rows, "release")
        self.assertEqual(Counter(x["primary"] for x in release), {
            "transcribe": 32, "classify": 27, "measure": 26, "match": 14, "track": 8,
            "locate": 7, "forecast": 5, "reconstruct": 3,
        })
        ready = tc.select(self.rows, "ready")
        self.assertEqual(Counter(x["primary"] for x in ready), {
            "transcribe": 13, "classify": 14, "measure": 27, "match": 50, "track": 24,
            "locate": 22, "forecast": 1, "reconstruct": 22, "decide": 7, "identify_bounds": 2,
        })
        self.assertEqual(len({r["domain"] for r in ready if r["primary"] == "match"}), 11)
        self.assertEqual(sum(max(Counter(x["capability"] for x in release if x["domain"] == domain).values())
                             for domain in tc.DOMAINS.values()), 96)

    def test_observed_cells_and_singletons(self):
        for scope, expected in [("release", (41, 15)), ("stage", (54, 28)), ("all", (78, 22))]:
            report = tc.coverage(tc.select(self.rows, scope), list(tc.OFFICIAL))
            self.assertEqual((report["occupied"], report["singletons"]), expected)
            self.assertEqual(report["possible"], 108)
            self.assertEqual(report["empty"], 108 - expected[0])
            self.assertEqual(sum(c["tasks"] for c in report["cells"]), report["known"])

    def test_every_two_axis_table_against_distinct_ids(self):
        for scope in tc.SCOPES:
            group = tc.select(self.rows, scope)
            for a, b in combinations(tc.AXES, 2):
                if {a, b} == {"primary", "work"}:
                    continue
                with self.subTest(scope=scope, rows=a, columns=b):
                    members = defaultdict(set)
                    for row in group:
                        for x in set(row[a].split("|")) - {"unknown"}:
                            for y in set(row[b].split("|")) - {"unknown"}:
                                members[x, y].add(row["task_id"])
                    result = tc.coverage(group, [a, b])
                    counts = {tuple(c["values"]): c["tasks"] for c in result["cells"]}
                    self.assertEqual(counts, {cell: len(ids) for cell, ids in members.items()})
                    self.assertEqual(result["known"], len(set().union(*members.values())))

    def test_unknown_is_missing_evidence(self):
        stats = tc.coverage(list(self.rows.values()), ["reference", "primary"])
        self.assertEqual((stats["tasks"], stats["known"], len(stats["unknown_ids"])), (362, 328, 34))
        self.assertTrue(all("unknown" not in cell["values"] for cell in stats["cells"]))

    def test_original_unresolved_cohort_and_review_status(self):
        rows = tc.reviewed_snapshot()
        reviewed = [r for r in rows.values() if r["review"]["batch"] == "initial"]
        # Sorted IDs with reference=unknown at d528b8a, joined with LF, no final LF.
        ids = "\n".join(sorted(r["task_id"] for r in reviewed))
        self.assertEqual(hashlib.sha256(ids.encode()).hexdigest(),
                         "544be346a01390b9ce879279d698ecbe3411f9c2b7282bdef260e968fba74688")
        for scope, expected in {"release": (21, 20, 24), "added": (12, 1, 0),
                                "ready": (9, 3, 0), "all": (42, 24, 24)}.items():
            counts = Counter(r["review"]["status"] for r in tc.select(rows, scope)
                             if r["review"]["batch"] == "initial")
            self.assertEqual(tuple(counts[s] for s in tc.REVIEW_STATES), expected)

    def test_followup_covers_the_complement(self):
        rows = tc.reviewed_snapshot()
        reviewed = [r for r in rows.values() if r["review"]["batch"] == "followup"]
        ids = "\n".join(sorted(r["task_id"] for r in reviewed))
        self.assertEqual(hashlib.sha256(ids.encode()).hexdigest(),
                         "2c1fb4de2c835e059cc4eb088681979080a9c68077e7416ec1150754de3fd966")
        for scope, expected in {"release": (29, 18, 10), "added": (24, 1, 0),
                                "ready": (166, 4, 0), "draft": (19, 1, 0), "all": (238, 24, 10)}.items():
            counts = Counter(r["review"]["status"] for r in tc.select(rows, scope)
                             if r["review"]["batch"] == "followup")
            self.assertEqual(tuple(counts[s] for s in tc.REVIEW_STATES), expected)
        self.assertEqual(len(rows), 362)
        for row in rows.values():
            review = row["review"]
            self.assertEqual(row["reference"] == "unknown", review["status"] == "unresolved")
            prefix = f"{tc.PROJECT}/blob/{row['head']}/tasks/{row['task_id']}/"
            self.assertTrue(any(url.startswith(prefix) for url in review["links"].values()))

    def test_reference_corrected_independently_of_media(self):
        rows = tc.reviewed_snapshot()
        for key, sources, status in (
            ("bio-bioscan-cryptic-001", "annotation", "documented"),
            ("geo-disaster-damage-001", "annotation", "partial"),
            ("game-dice-cup-001", "unknown", "unresolved"),
            ("game-15puzzle-blind-001", "record|derivation", "documented"),
            ("geo-terrain-multisensor-001", "construction", "documented"),
        ):
            self.assertEqual((rows[key]["reference"], rows[key]["review"]["status"]), (sources, status))

    def test_batch_and_status_filters_intersect(self):
        args = ["--format", "json", "--scope", "all", "--axes", "reference"]
        initial = json.loads(cli(*args, "--batch", "initial"))
        later = json.loads(cli(*args, "--batch", "followup"))
        self.assertEqual((initial["tasks"], initial["known"]), (90, 66))
        self.assertEqual((later["tasks"], later["known"]), (272, 262))
        self.assertFalse(set(initial["reviews"]) & set(later["reviews"]))
        self.assertEqual(set(initial["reviews"]) | set(later["reviews"]), set(self.rows))
        missing = json.loads(cli(*args, "--batch", "followup", "--review", "unresolved"))
        self.assertEqual(sorted(missing["reviews"]), later["unknown_ids"])
        self.assertEqual(missing["tasks"], 10)
        draft = json.loads(cli("--scope", "draft", "--batch", "initial", "--format", "json"))
        self.assertEqual(draft["reviews"], {})
        cli("--batch", "followup", "--add", "ind-edge-forensics-001", error=True)
        cli("--batch", "initial", "--report", error=True)

    def test_audit_selection_keeps_partial_separate(self):
        args = ["--format", "json", "--scope", "all", "--axes", "reference"]
        result = json.loads(cli(*args, "--review", "audited"))
        self.assertEqual((result["tasks"], result["known"], len(result["reviews"])), (362, 328, 362))
        self.assertEqual(len(result["unknown_ids"]), 34)
        part = json.loads(cli(*args, "--review", "partial"))
        self.assertEqual((part["tasks"], part["known"]), (48, 48))
        self.assertIn("ind-pulley-phase-001", part["reviews"])
        self.assertNotIn("ind-composite-tap-001", part["reviews"])
        unresolved = json.loads(cli(*args, "--review", "unresolved"))
        self.assertEqual((unresolved["known"], unresolved["occupied"]), (0, 0))
        self.assertEqual(sorted(unresolved["reviews"]), result["unknown_ids"])
        self.assertNotIn("reviews", json.loads(cli(*args)))

    def test_audit_filters_and_historical_pins(self):
        res = json.loads(cli("--review", "documented", "--scope", "ready", "--format", "json",
                             "--where", "primary=match"))
        self.assertGreater(res["tasks"], 0)
        self.assertTrue(all(self.rows[k]["primary"] == "match" for k in res["reviews"]))
        cli("--review", "partial", "--add", "ind-edge-forensics-001", error=True)
        cli("--report", "--review", "audited", error=True)
        shared = next(r for r in tc.select(tc.reviewed_snapshot(), "stage")
                      if r["origin"] == "both" and "review" in r)
        self.assertEqual(shared["head"], tc.STAGE)
        self.assertTrue(any(tc.MAIN in url for url in shared["review"]["links"].values()))

    def test_snapshot_tables_reproduce(self):
        self.assertEqual(cli("--report"), (tc.DATA / "RESULTS.md").read_text(encoding="utf-8"))

    def test_primary_and_secondary_have_separate_counts(self):
        row = self.rows["comm-fracture-join-001"]
        self.assertEqual(tc.coverage([row], ["primary"])["occupied"], 1)
        report = tc.coverage([row], ["work", "subject"])
        self.assertEqual(report["tasks"], 1)
        self.assertEqual(report["occupied"], 4)
        self.assertTrue(all(cell["tasks"] == 1 for cell in report["cells"]))

    def test_increment_is_relative_to_selected_axes(self):
        args = ["--format", "json", "--add", "ind-edge-forensics-001"]
        coarse = json.loads(cli(*args, "--axes", "domain,primary"))
        fine = json.loads(cli(*args, "--axes", "subject,primary,observation"))
        self.assertEqual(coarse["addition"]["new_cells"], [])
        self.assertEqual(coarse["addition"]["prior_support"][0]["tasks"], 4)
        self.assertEqual(fine["addition"]["new_cells"], [["manufacturing", "classify", "microscopy"]])
        self.assertEqual(fine["addition"]["previously_singleton"], [["inspection", "classify", "microscopy"]])
        self.assertEqual(fine["tasks"], 122)

    def test_no_recounting_or_comparing_outside_filters(self):
        cli("--scope", "all", "--add", "ind-edge-forensics-001", error=True)
        cli("--where", "primary=match", "--add", "ind-edge-forensics-001", error=True)
        cli("--scope", "stage", "--add", "geo-blast-distance-001", error=True)

    def test_filter_intersection_and_empty_subset(self):
        result = json.loads(cli("--format", "json", "--scope", "ready", "--where", "primary=match",
                                "--where", "capability=II. Hyper-Capacity", "--axes", "modality"))
        self.assertEqual(result["tasks"], 17)
        result = json.loads(cli("--format", "json", "--where", "interaction=request"))
        self.assertEqual((result["tasks"], result["occupied"], result["cells"]), (0, 0, []))

    def test_invalid_dimensions(self):
        for arg in ["", "capability,primary,domain,time", "domain,domain", "work,primary", "bogus", "work,"]:
            with self.subTest(arg=arg):
                cli("--axes", arg, error=True)
        cli("--where", "interaction=maybe", error=True)
        cli("--add", "", error=True)
        cli("--report", "--scope", "draft", error=True)


class LocalTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.task = self.root / "med-audit-001"
        self.task.mkdir()
        self.conf = self.task / "task.toml"
        self.conf.write_text(
            '[task]\nname = "vle/med-audit-001"\n[metadata]\ndomain = "D02 Clinical Medicine"\n'
            'capability = "I. Micro-Perception"\nmodality = "multi_image"\n', encoding="utf-8")
        self.path = self.root / "notes.csv"
        self.row = dict.fromkeys(tc.PROFILE_FIELDS, "unknown")
        self.row.update(task_id=self.task.name, summary_zh="", primary="identify_bounds", secondary="locate",
                        observation="tomography", answer="set|exact")

    def write(self, *rows):
        with self.path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=tc.PROFILE_FIELDS)
            writer.writeheader()
            writer.writerows(rows)

    def test_legacy_task_without_profile(self):
        args = ["--tasks", str(self.root), "--format", "json"]
        result = json.loads(cli(*args))
        self.assertEqual((result["known"], result["occupied"]), (1, 1))
        result = json.loads(cli(*args, "--axes", "primary"))
        self.assertEqual(result["unknown_ids"], [self.task.name])
        self.assertEqual(result["occupied"], 0)
        self.assertEqual(list(self.task.iterdir()), [self.conf])

    def test_new_task_and_no_inference_for_unannotated_axes(self):
        self.write(self.row)
        args = ["--add-dir", str(self.task), "--axes", "primary,answer", "--format", "json"]
        self.assertFalse(json.loads(cli(*args))["addition"]["known"])
        result = json.loads(cli(*args, "--add-profile", str(self.path)))
        self.assertEqual(len(result["addition"]["new_cells"]), 2)
        self.assertEqual(result["tasks"], 122)
        self.assertIn("Increment unknown", cli("--axes", "primary", "--add-dir", str(self.task)))

    def test_addition_needs_one_matching_row_when_profile_provided(self):
        for rows in ([], [dict(self.row, task_id="med-other-001")],
                     [self.row, dict(self.row, task_id="med-other-001")]):
            with self.subTest(length=len(rows)):
                self.write(*rows)
                cli("--add-dir", str(self.task), "--add-profile", str(self.path), error=True)

    def test_malformed_profiles(self):
        for change in (dict(primary="typo"), dict(secondary="identify_bounds"), dict(answer="set|set"),
                       dict(reference="unknown|measurement"), dict(subject=""), dict(interaction="fixed|request")):
            with self.subTest(change=change):
                self.write(dict(self.row, **change))
                with self.assertRaises(ValueError):
                    tc.profiles(self.path)
        self.write(self.row, self.row)
        with self.assertRaises(ValueError):
            tc.profiles(self.path)
        self.write(dict(self.row, task_id="med-different-001"))
        cli("--tasks", str(self.root), "--profiles", str(self.path), error=True)

    def test_reject_inconsistent_manifest(self):
        original = self.conf.read_text(encoding="utf-8")
        for old, new in [("med-audit", "med-other"), ("D02", "D03"), ("multi_image", "other"),
                         ("multi_image", "silent_video"), ("Micro", "Major")]:
            self.conf.write_text(original.replace(old, new), encoding="utf-8")
            cli("--tasks", str(self.root), error=True)
        for n in ("NaN", "inf", "0", "-1", True):
            with self.assertRaises(ValueError):
                tc.duration("case", "silent_video", n)

    def test_roster_consistency(self):
        source = (tc.DATA / "roster.csv").read_text(encoding="utf-8")
        for bad in [source + source.splitlines()[1] + "\n", source.replace(",ready,", ",both,", 1),
                    source.replace(",new-task|v0.2-candidate,", ",v0.2-candidate,", 1),
                    source.replace(",ready,", ",orphan,", 1)]:
            (self.root / "roster.csv").write_text(bad, encoding="utf-8")
            with self.assertRaises(ValueError):
                tc.snapshot(self.root)
        with self.assertRaises(ValueError):
            tc.annotate(tc.snapshot(), {}, complete=True)

    def test_review_validation(self):
        row = {"task_id": "med-audit-001", "reference": "unknown"}
        record = [row["task_id"], "unresolved", "No source log.", "instruction.md#L1"]
        for bad in ([], [record, record], [["bad", *record[1:]]],
                    [[record[0], "documented", *record[2:]]],
                    [[record[0], "other", *record[2:]]],
                    [[*record[:2], "", record[3]]],
                    [[*record[:3], "https://example.org/external"]],
                    [[*record[:3], "../task.toml"]], [[*record[:3], "javascript:alert(1)"]]):
            with self.subTest(bad=bad):
                with self.path.open("w", newline="", encoding="utf-8") as stream:
                    writer = csv.writer(stream)
                    writer.writerow(["task_id", "status", "note", "evidence"])
                    writer.writerows(bad)
                with self.assertRaises(ValueError):
                    tc.review_references({row["task_id"]: dict(row, head=tc.MAIN)}, {"initial": self.path})

    def test_known_sources_need_one_review_across_batches(self):
        key = "med-audit-001"
        rows = {key: {"reference": "annotation", "head": tc.MAIN}}
        header = "task_id,status,note,evidence\n"
        paths = {"initial": self.path, "followup": self.root / "more.csv"}
        for path in paths.values():
            path.write_text(header, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Missing reference reviews"):
            tc.review_references(rows, paths)
        for path in paths.values():
            path.write_text(header + f"{key},documented,Source masks.,task.toml\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate reference review"):
            tc.review_references(rows, paths)

    def test_no_historical_review_on_local_tasks(self):
        cli("--tasks", str(self.root), "--batch", "initial", error=True)
        cli("--tasks", str(self.root), "--review", "audited", error=True)
        local = cli("--tasks", str(self.root), "--format", "html")
        payload = json.loads(local.split('id="payload" type="application/json">')[1].split("</script>")[0])
        self.assertNotIn("review", payload["rows"][0])

    def test_html_payload_and_scope_projection(self):
        summary = "</script><b>sample</b>"
        self.write(dict(self.row, summary_zh=summary))
        local = cli("--tasks", str(self.root), "--profiles", str(self.path), "--format", "html")
        self.assertNotIn(summary, local)
        self.assertNotIn("__DATA__", local)
        page = cli("--scope", "all", "--format", "html")
        data = json.loads(page.split('id="payload" type="application/json">')[1].split("</script>")[0])
        self.assertEqual(len(data["rows"]), 362)
        self.assertEqual(sum("review" in r for r in data["rows"]), 362)
        self.assertEqual(Counter(r["review"]["batch"] for r in data["rows"]), {"initial": 90, "followup": 272})
        self.assertEqual(len(data["scopes"]["stage"]), 131)
        self.assertEqual(len(data["scopes"]["release"]), 122)
        cli("--format", "html", "--axes", "work", error=True)


if __name__ == "__main__":
    unittest.main()
