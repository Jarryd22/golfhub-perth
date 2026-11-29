"""Offline course-identity boundary regressions; no provider or UI workers."""
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from app import shared_cache as cache


class CacheCourseIdentityTests(unittest.TestCase):
    date = "2033-01-02"
    holes = "18"

    def setUp(self):
        runtime = self.enterContext(tempfile.TemporaryDirectory(prefix="golfhub-course-identity-"))
        self.enterContext(patch.object(cache, "LOCAL_CACHE_DIR", Path(runtime) / "cache"))
        self.enterContext(patch("socket.create_connection", side_effect=AssertionError("Offline test")))
        self.enterContext(patch("socket.socket.connect", side_effect=AssertionError("Offline test")))
        self.enterContext(patch("webbrowser.open", side_effect=AssertionError("Offline test")))
        self.path = cache.local_snapshot_path(self.date, self.holes)

    @staticmethod
    def result(**extra):
        return {"site_name": "Araluen", "decorated_rows": [], "error": None, **extra}

    def snapshot(self, *results):
        return {"schema": cache.CACHE_SCHEMA, "date": self.date, "holes": self.holes,
                "generated_at": "2033-01-02T00:00:00Z", "results": list(results)}

    def write_raw(self, payload):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    def fetch(self, payload):
        with (
            patch.object(cache, "_cache_base_url", return_value="https://example.invalid/cache"),
            patch.object(cache.urllib.request, "urlopen",
                         return_value=io.BytesIO(json.dumps(payload).encode())) as request,
        ):
            actual = cache.fetch_shared_snapshot(self.date, self.holes)
        request.assert_called_once()
        self.assertEqual(request.call_args.args[0].full_url,
                         f"https://example.invalid/cache/{self.date}/{self.holes}.json")
        return actual

    def invalid_results(self):
        missing = self.result()
        del missing["site_name"]
        yield "missing", missing
        for value in (None, False, 23, 4.5, [], {}):
            yield repr(value), self.result(site_name=value)

    def test_validator_rejects_missing_or_nonstring_identity_without_mutation(self):
        for label, result in self.invalid_results():
            with self.subTest(identity=label):
                payload = self.snapshot(result)
                before = copy.deepcopy(payload)
                with self.assertRaises(ValueError):
                    cache.validate_snapshot(payload, self.date, self.holes)
                self.assertEqual(payload, before)

    def test_local_invalid_identity_is_ignored_without_rewriting_saved_bytes(self):
        for label, result in self.invalid_results():
            with self.subTest(identity=label):
                self.write_raw(self.snapshot(result))
                before = self.path.read_bytes()
                self.assertIsNone(cache.load_local_snapshot(self.date, self.holes))
                self.assertEqual(self.path.read_bytes(), before)
                self.assertFalse(self.path.with_suffix(".tmp").exists())

    def test_invalid_download_preserves_previous_usable_snapshot(self):
        previous = self.snapshot(self.result(decorated_rows=[{"minutes": 480, "spots": 4}]))
        for label, result in self.invalid_results():
            with self.subTest(identity=label):
                self.write_raw(previous)
                before = self.path.read_bytes()
                self.assertIsNone(self.fetch(self.snapshot(result)))
                self.assertEqual(self.path.read_bytes(), before)
                self.assertEqual(cache.load_local_snapshot(self.date, self.holes), previous)
                self.assertFalse(self.path.with_suffix(".tmp").exists())

    def test_invalid_download_does_not_create_a_saved_snapshot(self):
        for value in ([], {}):
            with self.subTest(identity=value):
                self.path.unlink(missing_ok=True)
                self.assertIsNone(self.fetch(self.snapshot(self.result(site_name=value))))
                self.assertFalse(self.path.exists())
                self.assertFalse(self.path.with_suffix(".tmp").exists())

    def test_local_mixed_payload_is_rejected_whole_at_each_record_position(self):
        for position in range(3):
            with self.subTest(position=position):
                results = [self.result(), self.result(site_name="Wembley")]
                results.insert(position, self.result(site_name=[]))
                self.write_raw(self.snapshot(*results))
                before = self.path.read_bytes()
                self.assertIsNone(cache.load_local_snapshot(self.date, self.holes))
                self.assertEqual(self.path.read_bytes(), before)

    def test_mixed_download_never_replaces_saved_snapshot_with_partial_courses(self):
        previous = self.snapshot(self.result(decorated_rows=[{"minutes": 480, "spots": 2}]))
        for position in range(3):
            with self.subTest(position=position):
                results = [self.result(), self.result(site_name="Wembley")]
                results.insert(position, self.result(site_name={}))
                self.write_raw(previous)
                before = self.path.read_bytes()
                self.assertIsNone(self.fetch(self.snapshot(*results)))
                self.assertEqual(self.path.read_bytes(), before)
                self.assertEqual(cache.load_local_snapshot(self.date, self.holes), previous)

    def test_known_unknown_and_empty_string_names_keep_optional_rows_and_metadata(self):
        row_variants = [{}, {"decorated_rows": None}, {"decorated_rows": []},
                        {"decorated_rows": [{"minutes": 540, "spots": 4, "custom": "kept"}]}]
        for name in ("Araluen", "Unknown future course", ""):
            for rows in row_variants:
                with self.subTest(name=name, rows=rows):
                    result = {"site_name": name, "custom": {"retained": True}, **rows}
                    payload = self.snapshot(result)
                    before = copy.deepcopy(payload)
                    self.assertIs(cache.validate_snapshot(payload, self.date, self.holes), payload)
                    self.assertEqual(payload, before)
                    self.assertEqual(self.fetch(payload), before)
                    self.assertEqual(cache.load_local_snapshot(self.date, self.holes), before)
                    self.assertEqual(json.loads(self.path.read_bytes()), before)

    def test_string_identity_does_not_weaken_nested_row_validation(self):
        for rows in ({}, "", [None], [False], [["nested"]], [{"minutes": 540}, 9]):
            with self.subTest(rows=rows):
                payload = self.snapshot(self.result(site_name="Unknown future course", decorated_rows=rows))
                with self.assertRaises(ValueError):
                    cache.validate_snapshot(payload, self.date, self.holes)
                self.write_raw(payload)
                before = self.path.read_bytes()
                self.assertIsNone(cache.load_local_snapshot(self.date, self.holes))
                self.assertIsNone(self.fetch(payload))
                self.assertEqual(self.path.read_bytes(), before)

    def test_valid_download_survives_save_failure_and_keeps_previous_file(self):
        previous = self.snapshot(self.result(decorated_rows=[{"minutes": 480, "spots": 2}]))
        self.write_raw(previous)
        before = self.path.read_bytes()
        fresh = self.snapshot(self.result(site_name="", decorated_rows=[{"minutes": 540, "spots": 4}]))
        with patch.object(Path, "write_text", side_effect=OSError("Synthetic disk full")):
            self.assertEqual(self.fetch(fresh), fresh)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(cache.load_local_snapshot(self.date, self.holes), previous)

    def test_unknown_age_metadata_does_not_hide_valid_string_identity_rows(self):
        for value in (None, True, 23, [], {}, "", "invalid timestamp"):
            with self.subTest(generated_at=value):
                payload = self.snapshot(self.result(decorated_rows=[{"minutes": 540, "spots": 4}]))
                payload["generated_at"] = value
                self.assertEqual(self.fetch(payload), payload)
                self.assertEqual(cache.load_local_snapshot(self.date, self.holes), payload)
                self.assertEqual(cache.cache_age_label(value), "saved earlier")
