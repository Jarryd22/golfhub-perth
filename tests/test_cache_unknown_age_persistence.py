"""Real-file durability checks for live results beside unknown-age saved courses."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from app import shared_cache as cache
from app.cache_observations import observation_label, snapshot_results


MISSING = object()


class UnknownAgePersistenceTests(unittest.TestCase):
    date = "2033-01-02"
    holes = "18"
    now = datetime(2033, 1, 2, 12, tzinfo=timezone.utc)
    old = "2033-01-02T09:00:00Z"

    def setUp(self):
        runtime = self.enterContext(tempfile.TemporaryDirectory(prefix="golfhub-unknown-age-persistence-"))
        self.enterContext(patch.object(cache, "LOCAL_CACHE_DIR", Path(runtime) / "cache"))
        self.clock = self.enterContext(patch.object(cache, "datetime", wraps=datetime))
        self.clock.now.return_value = self.now
        for target in ("socket.create_connection", "socket.socket.connect", "socket.getaddrinfo", "webbrowser.open"):
            self.enterContext(patch(target, side_effect=AssertionError("Offline durability test")))
        self.path = cache.local_snapshot_path(self.date, self.holes)

    def result(self, name="Araluen", minutes=540, **extra):
        return {"site_name": name, "error": None, "weather": {"label": "Cloudy"},
                "decorated_rows": [{"minutes": minutes, "spots": 4,
                                    "source_url": f"https://example.invalid/{name}?date={self.date}&holes={self.holes}&minutes={minutes}"}],
                **extra}

    def seed(self, results, generated_at=None, date=None, holes=None):
        payload = {"schema": 1, "date": date or self.date, "holes": holes or self.holes,
                   "results": deepcopy(results)}
        if generated_at is not MISSING:
            payload["generated_at"] = generated_at
        cache.save_local_snapshot(payload)
        return payload

    def persist(self, incoming):
        original = deepcopy(incoming)
        saved_before = self.path.read_bytes() if self.path.exists() else None
        merged = cache.make_live_snapshot(self.date, self.holes, incoming)
        self.assertEqual(incoming, original)
        self.assertEqual(self.path.read_bytes() if self.path.exists() else None, saved_before,
                         "Building the merged snapshot must not write it")
        cache.save_local_snapshot(merged)
        loaded = cache.load_local_snapshot(self.date, self.holes)
        self.assertEqual(loaded, merged)
        self.assertFalse(self.path.with_suffix(".tmp").exists())
        return loaded

    @staticmethod
    def indexed(payload):
        return {result["site_name"]: result for result in payload["results"]}

    def observed(self, payload, name):
        return next(result for result in snapshot_results(payload) if result["site_name"] == name)

    def assert_unknown(self, payload, name="Maylands"):
        result = self.observed(payload, name)
        self.assertIsNone(cache.timestamp(result.get("checked_at")))
        self.assertTrue(observation_label(result, now=self.clock.now.return_value).endswith("time unavailable"))

    def assert_known(self, payload, name, expected):
        result = self.observed(payload, name)
        self.assertEqual(cache.timestamp(result.get("checked_at")), expected)
        self.assertTrue(observation_label(result, now=self.clock.now.return_value).startswith("Last checked "))

    def test_fresh_course_is_durable_beside_every_falsy_or_missing_prior_age(self):
        variants = [("missing", MISSING), ("null", None), ("false", False), ("zero", 0),
                    ("empty text", ""), ("empty list", []), ("empty object", {})]
        for label, value in variants:
            with self.subTest(prior_age=label):
                prior_b = self.result("Maylands", 480, custom={"keep": [1, 2]})
                self.seed([prior_b], generated_at=value)
                fresh = self.result(minutes=600)
                fresh["decorated_rows"].append({"minutes": 960, "spots": 1,
                                               "source_url": f"https://example.invalid/Araluen?date={self.date}&holes=18&minutes=960"})
                loaded = self.persist([fresh])
                self.assertIsNone(loaded["generated_at"])
                rows = self.indexed(loaded)
                self.assertEqual(set(rows), {"Araluen", "Maylands"})
                self.assertEqual(rows["Araluen"]["decorated_rows"], fresh["decorated_rows"])
                for key, expected in prior_b.items():
                    self.assertEqual(rows["Maylands"][key], expected)
                self.assert_known(loaded, "Araluen", self.now)
                self.assert_unknown(loaded)

    def test_known_course_update_persists_without_redating_unknown_companion(self):
        prior_a = self.result(checked_at=self.old)
        prior_b = self.result("Maylands", 480)
        self.seed([prior_a, prior_b])
        fresh = self.result(minutes=600)
        loaded = self.persist([fresh])
        self.assertEqual(self.indexed(loaded)["Araluen"]["decorated_rows"], fresh["decorated_rows"])
        self.assertEqual(self.indexed(loaded)["Maylands"]["decorated_rows"], prior_b["decorated_rows"])
        self.assert_known(loaded, "Araluen", self.now)
        self.assert_unknown(loaded)

    def test_repeated_merge_save_load_cycles_keep_new_rows_and_old_age_unknown(self):
        prior_b = self.result("Maylands", 480)
        self.seed([prior_b])
        for hour, minute in ((0, 540), (1, 600), (2, 660)):
            with self.subTest(cycle=hour):
                current = self.now + timedelta(hours=hour)
                self.clock.now.return_value = current
                fresh = self.result(minutes=minute)
                loaded = self.persist([fresh])
                self.assertEqual(self.indexed(loaded)["Araluen"]["decorated_rows"], fresh["decorated_rows"])
                self.assertEqual(self.indexed(loaded)["Maylands"]["decorated_rows"], prior_b["decorated_rows"])
                self.assert_known(loaded, "Araluen", current)
                self.assert_unknown(loaded)

    def test_successful_checked_empty_update_is_durable_without_erasing_unknown_course(self):
        self.seed([self.result(checked_at=self.old), self.result("Maylands", 480)])
        loaded = self.persist([self.result(decorated_rows=[])])
        self.assertEqual(self.indexed(loaded)["Araluen"]["decorated_rows"], [])
        self.assertIsNone(self.indexed(loaded)["Araluen"]["error"])
        self.assert_known(loaded, "Araluen", self.now)
        self.assert_unknown(loaded)
        self.assertEqual(self.indexed(loaded)["Maylands"]["decorated_rows"][0]["minutes"], 480)

    def test_omission_and_failed_refresh_preserve_unknown_age_and_failure_provenance(self):
        prior_b = self.result("Maylands", 480)
        self.seed([self.result(checked_at=self.old), prior_b])
        first = self.persist([self.result(minutes=600)])
        self.assert_unknown(first)
        self.assertFalse(self.indexed(first)["Maylands"].get("stale"))
        self.assertNotIn("last_refresh_attempt_at", self.indexed(first)["Maylands"])
        for hour, reason in ((1, "First timeout"), (2, "Second timeout")):
            with self.subTest(reason=reason):
                current = self.now + timedelta(hours=hour)
                self.clock.now.return_value = current
                loaded = self.persist([self.result("Maylands", error=reason, decorated_rows=[])])
                retained = self.indexed(loaded)["Maylands"]
                self.assertEqual(retained["decorated_rows"], prior_b["decorated_rows"])
                self.assertIsNone(retained["error"])
                self.assertTrue(retained["stale"])
                self.assertEqual(retained["stale_reason"], reason)
                self.assertEqual(cache.timestamp(retained["last_refresh_attempt_at"]), current)
                self.assert_unknown(loaded)
                self.assert_known(loaded, "Araluen", self.now)

    def test_refreshing_last_unknown_course_restores_a_fully_known_snapshot(self):
        for checked_empty in (False, True):
            with self.subTest(checked_empty=checked_empty):
                self.seed([self.result(checked_at=self.old), self.result("Maylands", 480)])
                fresh_b = self.result("Maylands", 600, decorated_rows=[] if checked_empty else self.result("Maylands", 600)["decorated_rows"])
                loaded = self.persist([fresh_b])
                self.assert_known(loaded, "Araluen", datetime(2033, 1, 2, 9, tzinfo=timezone.utc))
                self.assert_known(loaded, "Maylands", self.now)
                self.assertEqual(self.indexed(loaded)["Maylands"]["decorated_rows"], fresh_b["decorated_rows"])
                self.assertEqual(cache.timestamp(loaded.get("generated_at")), self.now)

    def test_known_and_truthy_malformed_course_ages_keep_existing_meaning(self):
        cases = [("known", self.old), ("bad text", "invalid timestamp"),
                 ("naive", "2033-01-02T09:00:00"), ("boolean", True),
                 ("number", 23), ("list", ["timestamp"]), ("object", {"epoch": 1})]
        for label, age in cases:
            with self.subTest(age=label):
                prior_b = self.result("Maylands", 480, checked_at=age)
                self.seed([prior_b], generated_at=self.old)
                loaded = self.persist([self.result(minutes=600)])
                self.assertEqual(self.indexed(loaded)["Maylands"], prior_b)
                self.assert_known(loaded, "Araluen", self.now)
                if label == "known":
                    self.assert_known(loaded, "Maylands", datetime(2033, 1, 2, 9, tzinfo=timezone.utc))
                else:
                    self.assert_unknown(loaded)

    def test_date_and_hole_keys_remain_isolated_and_saved_urls_keep_context(self):
        self.seed([self.result("Maylands", 480)])
        other_keys = [(self.date, "9"), ("2033-01-03", "18")]
        for date, holes in other_keys:
            other = self.result("Maylands", 480)
            other["decorated_rows"][0]["source_url"] = (
                f"https://example.invalid/Maylands?date={date}&holes={holes}&minutes=480")
            self.seed([other], date=date, holes=holes)
        original = {str(cache.local_snapshot_path(date, holes)): cache.local_snapshot_path(date, holes).read_bytes()
                    for date, holes in other_keys}
        fresh = self.result(minutes=600)
        loaded = self.persist([fresh])
        self.assertEqual((loaded["date"], loaded["holes"]), (self.date, self.holes))
        self.assertEqual(self.indexed(loaded)["Araluen"]["decorated_rows"], fresh["decorated_rows"])
        self.assert_known(loaded, "Araluen", self.now)
        self.assert_unknown(loaded)
        for path, before in original.items():
            self.assertEqual(Path(path).read_bytes(), before)

    def test_invalid_incoming_results_still_preserve_previous_file(self):
        self.seed([self.result("Maylands", 480)])
        before = self.path.read_bytes()
        for invalid in (self.result(name=[]), self.result(decorated_rows=[None])):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    cache.save_local_snapshot(cache.make_live_snapshot(self.date, self.holes, [invalid]))
                self.assertEqual(self.path.read_bytes(), before)

    def test_generic_save_and_shared_download_keep_full_snapshot_replacement(self):
        replacement = {"schema": 1, "date": self.date, "holes": self.holes,
                       "generated_at": None, "results": [self.result(minutes=600)]}
        for source in ("save", "download"):
            with self.subTest(source=source):
                self.seed([self.result(checked_at=self.old), self.result("Maylands", 480)])
                if source == "save":
                    cache.save_local_snapshot(replacement)
                else:
                    with (patch.object(cache, "_cache_base_url", return_value="https://example.invalid/cache"),
                          patch.object(cache.urllib.request, "urlopen", return_value=io.BytesIO(json.dumps(replacement).encode()))):
                        self.assertEqual(cache.fetch_shared_snapshot(self.date, self.holes), replacement)
                self.assertEqual(cache.load_local_snapshot(self.date, self.holes), replacement)
