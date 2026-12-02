"""Offline live-subset persistence contracts using real isolated cache files."""
from copy import deepcopy
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from app import shared_cache as cache
from app.cache_observations import observation_label, snapshot_results


class LiveSubsetSnapshotTests(unittest.TestCase):
    date = "2033-01-02"
    holes = "18"
    old = "2033-01-02T10:00:00Z"
    now = datetime(2033, 1, 2, 12, 0, tzinfo=timezone.utc)

    def setUp(self):
        runtime = self.enterContext(tempfile.TemporaryDirectory(prefix="golfhub-subset-merge-"))
        self.enterContext(patch.object(cache, "LOCAL_CACHE_DIR", Path(runtime) / "cache"))
        clock = self.enterContext(patch.object(cache, "datetime", wraps=datetime))
        clock.now.return_value = self.now
        for target in ("socket.create_connection", "socket.socket.connect", "socket.getaddrinfo", "webbrowser.open"):
            self.enterContext(patch(target, side_effect=AssertionError("Offline merge test")))
        self.path = cache.local_snapshot_path(self.date, self.holes)

    def result(self, name="Araluen", minutes=540, **extra):
        return {"site_name": name, "error": None,
                "decorated_rows": [{"minutes": minutes, "spots": 4,
                                    "booking_uri": f"https://example.invalid/{name}?date={self.date}&holes={self.holes}"}],
                **extra}

    def previous(self, *results, **extra):
        payload = {"schema": 1, "date": self.date, "holes": self.holes,
                   "generated_at": self.old, "results": list(results), **extra}
        cache.save_local_snapshot(payload)
        return payload

    def merge(self, results, date=None, holes=None):
        return cache.make_live_snapshot(date or self.date, holes or self.holes, results)

    @staticmethod
    def indexed(payload):
        return {result["site_name"]: result for result in payload["results"]}

    def test_subset_retains_unqueried_rows_time_uri_and_metadata_without_mutation(self):
        maylands = self.result("Maylands", 480, custom={"keep": [1, 2]},
                               weather={"label": "Cloudy", "temperature": 20}, status="available")
        maylands["decorated_rows"].extend([
            {"minutes": 360, "spots": 1, "source_url": f"https://example.invalid/Maylands?date={self.date}&holes=18&time=0600"},
            {"minutes": 960, "spots": 4, "source_url": f"https://example.invalid/Maylands?date={self.date}&holes=18&time=1600"},
        ])
        previous = self.previous(self.result(), maylands)
        saved = self.path.read_bytes()
        fresh = [self.result(minutes=600)]
        original = deepcopy(fresh)
        merged = self.merge(fresh)
        courses = self.indexed(merged)
        self.assertEqual(set(courses), {"Araluen", "Maylands"})
        self.assertEqual(courses["Maylands"], dict(previous["results"][1], checked_at=self.old))
        self.assertEqual(courses["Araluen"], dict(fresh[0], checked_at=merged["generated_at"]))
        self.assertEqual(fresh, original)
        self.assertEqual(self.path.read_bytes(), saved, "Building a merge must not write it")
        cache.save_local_snapshot(merged)
        self.assertEqual(cache.load_local_snapshot(self.date, self.holes), merged)
        self.assertEqual(courses["Maylands"]["decorated_rows"], previous["results"][1]["decorated_rows"])

    def test_carried_explicit_checked_or_stale_time_takes_precedence_over_old_envelope(self):
        for fields, expected in (({"checked_at": "2033-01-02T08:00:00Z", "stale_since": "2033-01-02T09:00:00Z"}, "2033-01-02T08:00:00Z"),
                                 ({"stale_since": "2033-01-02T09:00:00Z"}, "2033-01-02T09:00:00Z")):
            with self.subTest(fields=fields):
                self.previous(self.result("Maylands", **fields))
                carried = self.indexed(self.merge([self.result()]))["Maylands"]
                self.assertEqual(carried["checked_at"], expected)

    def test_failed_query_keeps_good_rows_and_repeated_failure_keeps_original_time(self):
        previous = self.previous(self.result(), self.result("Maylands", 480))
        for reason in ("First timeout", "Second timeout"):
            with self.subTest(reason=reason):
                merged = self.merge([self.result(error=reason, decorated_rows=[])])
                courses = self.indexed(merged)
                kept = courses["Araluen"]
                self.assertEqual(kept["decorated_rows"], previous["results"][0]["decorated_rows"])
                self.assertIsNone(kept["error"])
                self.assertTrue(kept["stale"])
                self.assertEqual(kept["stale_reason"], reason)
                self.assertEqual(kept["checked_at"], self.old)
                self.assertEqual(kept["last_refresh_attempt_at"], merged["generated_at"])
                self.assertEqual(courses["Maylands"], dict(previous["results"][1], checked_at=self.old))
                cache.save_local_snapshot(merged)

    def test_successful_empty_query_replaces_old_rows_for_only_that_course(self):
        previous = self.previous(self.result(), self.result("Maylands", 480))
        empty = self.result(decorated_rows=[])
        merged = self.merge([empty])
        courses = self.indexed(merged)
        self.assertEqual(courses["Araluen"], dict(empty, checked_at=merged["generated_at"]))
        self.assertEqual(courses["Maylands"], dict(previous["results"][1], checked_at=self.old))
        self.assertFalse(courses["Araluen"].get("stale"))

    def test_successful_recovery_replaces_stale_record_and_clears_old_failure_metadata(self):
        self.previous(self.result(stale=True, stale_reason="Old timeout", last_refresh_attempt_at=self.old))
        fresh = self.result(minutes=600)
        merged = self.merge([fresh])
        self.assertEqual(merged["results"], [dict(fresh, checked_at=merged["generated_at"])])

    def test_cold_and_other_search_keys_keep_existing_exact_snapshot_shape(self):
        self.previous(self.result("Maylands", 480))
        before = self.path.read_bytes()
        for date, holes in (("2033-01-03", "18"), (self.date, "9")):
            with self.subTest(date=date, holes=holes):
                fresh = [self.result()]
                merged = self.merge(fresh, date=date, holes=holes)
                self.assertEqual(merged, cache.make_snapshot(date, holes, fresh))
                self.assertNotIn("checked_at", merged["results"][0])
                self.assertFalse(cache.local_snapshot_path(date, holes).exists())
                self.assertEqual(self.path.read_bytes(), before)

    def test_invalid_incoming_identity_or_rows_never_replaces_valid_saved_bytes(self):
        self.previous(self.result("Maylands"))
        before = self.path.read_bytes()
        for invalid in (self.result(name=[]), self.result(name={}), self.result(decorated_rows=[None])):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    cache.save_local_snapshot(self.merge([invalid]))
                self.assertEqual(self.path.read_bytes(), before)

    def test_invalid_previous_snapshot_is_not_carried_into_valid_live_results(self):
        self.previous(self.result(name=[]))
        before = self.path.read_bytes()
        fresh = [self.result()]
        merged = self.merge(fresh)
        self.assertEqual(merged, cache.make_snapshot(self.date, self.holes, fresh))
        self.assertEqual(self.path.read_bytes(), before)

    def test_unknown_carried_age_fails_closed_without_relabelling_rows_as_fresh(self):
        for unknown in (None, False, 0, "", [], {}):
            with self.subTest(unknown=unknown):
                self.previous(self.result("Maylands"), generated_at=unknown)
                before = self.path.read_bytes()
                with self.assertRaises(ValueError):
                    cache.save_local_snapshot(self.merge([self.result()]))
                self.assertEqual(self.path.read_bytes(), before)
                self.assertFalse(self.path.with_suffix(".tmp").exists())

    def test_truthy_invalid_carried_time_remains_unknown_instead_of_new_envelope_age(self):
        for value in ("invalid timestamp", "2033-01-02T10:00:00", {"epoch": 1}):
            with self.subTest(value=value):
                self.previous(self.result("Maylands", checked_at=value))
                merged = self.merge([self.result()])
                carried = next(r for r in snapshot_results(merged) if r["site_name"] == "Maylands")
                self.assertEqual(carried["checked_at"], value)
                self.assertEqual(observation_label(carried, now=self.now), "Check time unavailable")

    def test_older_or_unknown_incoming_time_cannot_replace_newer_known_observation(self):
        prior = self.result(checked_at="2033-01-02T11:00:00Z")
        for incoming_time in ("2033-01-02T10:30:00Z", "invalid timestamp", "2033-01-02T11:30:00"):
            with self.subTest(incoming_time=incoming_time):
                self.previous(prior)
                merged = self.merge([self.result(minutes=600, checked_at=incoming_time)])
                self.assertEqual(merged["results"], [prior])

    def test_equal_or_newer_aware_observation_replaces_previous_without_using_clock_order(self):
        prior = self.result(checked_at="2033-01-02T11:00:00Z")
        for incoming_time in ("2033-01-02T19:00:00+08:00", "2033-01-02T11:01:00Z"):
            with self.subTest(incoming_time=incoming_time):
                self.previous(prior)
                fresh = self.result(minutes=600, checked_at=incoming_time)
                self.assertEqual(self.merge([fresh])["results"], [fresh])

    def test_extreme_aware_comparison_overflow_preserves_existing_file(self):
        for extreme in ("0001-01-01T00:00:00+23:59", "9999-12-31T23:59:59-23:59"):
            for source in ("previous", "incoming"):
                with self.subTest(extreme=extreme, source=source):
                    prior = self.result(checked_at=extreme if source == "previous" else self.old)
                    self.previous(prior)
                    before = self.path.read_bytes()
                    fresh = self.result(checked_at=extreme if source == "incoming" else self.old)
                    with self.assertRaises(OverflowError):
                        cache.save_local_snapshot(self.merge([fresh]))
                    self.assertEqual(self.path.read_bytes(), before)

    def test_future_prior_is_retained_by_ordering_and_still_labelled_as_future(self):
        prior = self.result(checked_at="2033-01-03T12:00:00Z")
        self.previous(prior)
        for empty_time in (None, ""):
            with self.subTest(empty_time=empty_time):
                merged = self.merge([self.result(decorated_rows=[], checked_at=empty_time)])
                self.assertEqual(merged["results"], [prior])
                self.assertEqual(observation_label(snapshot_results(merged)[0], now=self.now),
                                 "Check time is in the future")

    def test_error_without_a_prior_good_course_stays_an_explicit_error(self):
        failure = self.result(error="Provider unavailable", decorated_rows=[])
        for has_other_course in (False, True):
            with self.subTest(has_other_course=has_other_course):
                self.path.unlink(missing_ok=True)
                if has_other_course:
                    self.previous(self.result("Maylands"))
                merged = self.merge([failure])
                actual = self.indexed(merged)["Araluen"]
                expected = dict(failure, checked_at=merged["generated_at"]) if has_other_course else failure
                self.assertEqual(actual, expected)
                self.assertEqual(actual["error"], "Provider unavailable")
                self.assertFalse(actual.get("stale"))

    def test_empty_incoming_subset_preserves_every_previous_course_and_its_old_time(self):
        previous = self.previous(self.result(), self.result("Maylands", 480))
        before = self.path.read_bytes()
        merged = self.merge([])
        self.assertEqual(merged["results"], [dict(result, checked_at=self.old) for result in previous["results"]])
        self.assertEqual(self.path.read_bytes(), before)

    def test_generic_save_and_shared_download_still_replace_complete_snapshots(self):
        fresh = cache.make_snapshot(self.date, self.holes, [self.result()])
        for source in ("generic save", "shared download"):
            with self.subTest(source=source):
                self.previous(self.result("Maylands"))
                if source == "generic save":
                    cache.save_local_snapshot(fresh)
                else:
                    with (patch.object(cache, "_cache_base_url", return_value="https://example.invalid/cache"),
                          patch.object(cache.urllib.request, "urlopen", return_value=io.BytesIO(json.dumps(fresh).encode()))):
                        self.assertEqual(cache.fetch_shared_snapshot(self.date, self.holes), fresh)
                self.assertEqual(cache.load_local_snapshot(self.date, self.holes), fresh)
