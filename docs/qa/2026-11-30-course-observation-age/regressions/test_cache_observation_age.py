"""Pure display-age regressions; no cache merge, persistence, provider or Qt work."""
import copy
from datetime import datetime, timedelta, timezone
import unittest

from app import cache_observations as observations


MISSING = object()


class CacheObservationAgeTests(unittest.TestCase):
    # 00:05 on January 3 in Perth, to exercise a local-date boundary explicitly.
    now = datetime(2033, 1, 2, 16, 5, tzinfo=timezone.utc)
    checked = "2033-01-02T15:58:00Z"
    stale_since = "2033-01-02T15:35:00Z"
    generated = "2033-01-02T16:04:00Z"

    def payload(self, checked_at=MISSING, stale_since=MISSING, generated_at=MISSING, **extra):
        result = {"site_name": "Araluen", "decorated_rows": [{"minutes": 540, "spots": 4}], **extra}
        if checked_at is not MISSING:
            result["checked_at"] = checked_at
        if stale_since is not MISSING:
            result["stale_since"] = stale_since
        return {"date": "2033-01-03", "holes": "18",
                "generated_at": self.generated if generated_at is MISSING else generated_at,
                "results": [result]}

    def annotate(self, payload):
        return observations.snapshot_results(payload)[0]

    def label(self, result):
        return observations.observation_label(result, now=self.now)

    def test_timestamp_precedence_keeps_check_and_snapshot_wording_distinct(self):
        cases = [
            ({"checked_at": self.checked, "stale_since": self.stale_since},
             self.checked, "check", "Last checked 7 minutes ago"),
            ({"stale_since": self.stale_since},
             self.stale_since, "check", "Last checked 30 minutes ago"),
            ({}, self.generated, "snapshot", "Snapshot updated 1 minute ago"),
        ]
        for fields, timestamp, kind, expected in cases:
            with self.subTest(fields=fields):
                payload = self.payload(**fields)
                before = copy.deepcopy(payload)
                result = self.annotate(payload)
                self.assertEqual(result["checked_at"], timestamp)
                self.assertEqual(result["_cache_observation_kind"], kind)
                self.assertEqual(self.label(result), expected)
                self.assertEqual(payload, before)

    def test_falsy_course_timestamps_preserve_runtime_fallback_precedence(self):
        for name, value in (("missing", MISSING), ("null", None), ("false", False),
                            ("zero", 0), ("empty string", ""), ("empty list", []), ("empty object", {})):
            with self.subTest(value=name, fallback="stale_since"):
                result = self.annotate(self.payload(checked_at=value, stale_since=self.stale_since))
                self.assertEqual(result["checked_at"], self.stale_since)
                self.assertEqual(result["_cache_observation_kind"], "check")
                self.assertEqual(self.label(result), "Last checked 30 minutes ago")
            with self.subTest(value=name, fallback="snapshot"):
                result = self.annotate(self.payload(checked_at=value, stale_since=value))
                self.assertEqual(result["checked_at"], self.generated)
                self.assertEqual(result["_cache_observation_kind"], "snapshot")
                self.assertEqual(self.label(result), "Snapshot updated 1 minute ago")

    def test_truthy_malformed_course_timestamps_never_become_fresh_snapshot_age(self):
        # Tuple is Python-only robustness coverage; all other fixtures are JSON values.
        values = [True, 23, 4.5, ["timestamp"], {"epoch": 1}, ("timestamp",),
                  "invalid timestamp", "2033-01-02T16:00:00"]
        for value in values:
            for source in ("checked_at", "stale_since"):
                with self.subTest(value=value, source=source):
                    fields = {"checked_at": value, "stale_since": self.stale_since}
                    if source == "stale_since":
                        fields = {"stale_since": value}
                    payload = self.payload(**fields)
                    before = copy.deepcopy(payload)
                    result = self.annotate(payload)
                    self.assertEqual(result["checked_at"], value)
                    self.assertEqual(result["_cache_observation_kind"], "check")
                    self.assertEqual(self.label(result), "Check time unavailable")
                    self.assertEqual(payload, before)

    def test_unknown_snapshot_timestamp_does_not_claim_a_check_or_fresh_age(self):
        cases = [("missing", MISSING), ("null", None), ("false", False), ("zero", 0),
                 ("empty string", ""), ("empty list", []), ("empty object", {}),
                 ("true", True), ("number", 23), ("list", ["timestamp"]),
                 ("object", {"epoch": 1}), ("malformed", "invalid timestamp"),
                 ("naive", "2033-01-02T16:00:00")]
        for name, value in cases:
            with self.subTest(value=name):
                payload = self.payload(generated_at=value)
                if value is MISSING:
                    del payload["generated_at"]
                before = copy.deepcopy(payload)
                result = self.annotate(payload)
                self.assertEqual(result["_cache_observation_kind"], "snapshot")
                self.assertEqual(self.label(result), "Snapshot time unavailable")
                self.assertEqual(payload, before)

    def test_minute_hour_boundaries_preserve_existing_grammar_without_expiry(self):
        cases = [(0, "less than a minute ago"), (59, "less than a minute ago"),
                 (60, "1 minute ago"), (119, "1 minute ago"), (120, "2 minutes ago"),
                 (3599, "59 minutes ago"), (3600, "1 hour ago"), (7200, "2 hours ago"),
                 (86400, "24 hours ago"), (259200, "72 hours ago")]
        for seconds, age in cases:
            with self.subTest(seconds=seconds):
                timestamp = (self.now - timedelta(seconds=seconds)).isoformat()
                result = self.annotate(self.payload(checked_at=timestamp))
                self.assertEqual(self.label(result), f"Last checked {age}")

    def test_equivalent_aware_offsets_keep_elapsed_age_across_perth_midnight(self):
        for timestamp in ("2033-01-02T15:58:00Z", "2033-01-02T15:58:00+00:00",
                          "2033-01-02T23:58:00+08:00", "2033-01-02T10:58:00-05:00"):
            with self.subTest(timestamp=timestamp):
                result = self.annotate(self.payload(checked_at=timestamp))
                self.assertEqual(self.label(result), "Last checked 7 minutes ago")
                snapshot = self.annotate(self.payload(generated_at=timestamp))
                self.assertEqual(self.label(snapshot), "Snapshot updated 7 minutes ago")

    def test_any_future_time_is_explicit_without_a_grace_period(self):
        for delta in (timedelta(microseconds=1), timedelta(seconds=60)):
            for kind in ("check", "snapshot"):
                with self.subTest(delta=delta, kind=kind):
                    timestamp = (self.now + delta).isoformat()
                    fields = {"checked_at": timestamp} if kind == "check" else {"generated_at": timestamp}
                    result = self.annotate(self.payload(**fields))
                    expected = "Check time is in the future" if kind == "check" else "Snapshot time is in the future"
                    self.assertEqual(self.label(result), expected)

    def test_saved_result_prefix_keeps_valid_unknown_and_future_meanings(self):
        future = (self.now + timedelta(seconds=1)).isoformat()
        cases = [({"checked_at": self.checked}, "Last checked 7 minutes ago"),
                 ({}, "Snapshot updated 1 minute ago"),
                 ({"checked_at": "invalid"}, "Check time unavailable"),
                 ({"generated_at": "invalid"}, "Snapshot time unavailable"),
                 ({"checked_at": future}, "Check time is in the future"),
                 ({"generated_at": future}, "Snapshot time is in the future")]
        for fields, expected in cases:
            with self.subTest(fields=fields):
                self.assertEqual(self.label(self.annotate(self.payload(stale=True, **fields))),
                                 f"Saved result - {expected}")

    def test_unannotated_unknown_kind_and_direct_courses_have_no_false_check_claim(self):
        cases = [
            {"checked_at": self.checked},
            {"checked_at": self.checked, "stale": True},
            {"checked_at": self.checked, "_cache_observation_kind": "unknown"},
            {"checked_at": self.checked, "_cache_observation_kind": None},
            {"checked_at": self.checked, "_cache_observation_kind": "check", "direct_booking": True},
            {"checked_at": "invalid", "_cache_observation_kind": "snapshot", "direct_booking": True, "stale": True},
        ]
        for result in cases:
            with self.subTest(result=result):
                before = copy.deepcopy(result)
                self.assertEqual(self.label(result), "")
                self.assertEqual(result, before)

    def test_annotations_replace_spoofed_kind_on_copies_without_changing_rows_or_metadata(self):
        rows = [{"minutes": 540, "spots": 4, "booking_uri": "https://example.invalid/book?date=2033-01-03&holes=18",
                 "unknown": {"keep": [1, 2]}}]
        payload = self.payload(_cache_observation_kind="check", unknown={"retain": True})
        payload["results"][0]["decorated_rows"] = rows
        payload["results"].append({"site_name": "Unknown future course", "decorated_rows": None,
                                   "checked_at": self.checked, "_cache_observation_kind": "snapshot"})
        before = copy.deepcopy(payload)
        results = observations.snapshot_results(payload)
        self.assertEqual(payload, before)
        self.assertIsNot(results, payload["results"])
        self.assertEqual([r["_cache_observation_kind"] for r in results], ["snapshot", "check"])
        self.assertIsNot(results[0], payload["results"][0])
        self.assertIsNot(results[1], payload["results"][1])
        self.assertIs(results[0]["decorated_rows"], rows)
        self.assertEqual(results[0]["unknown"], {"retain": True})
        self.assertIsNone(results[1]["decorated_rows"])
        self.assertEqual(results[1]["site_name"], "Unknown future course")
        results[0]["site_name"] = "Changed output only"
        self.assertEqual(payload, before)

    def test_provider_error_result_reports_check_time_without_success_wording(self):
        for stale in (False, True):
            with self.subTest(stale=stale):
                result = self.annotate(self.payload(checked_at=self.checked, error="Provider unavailable", stale=stale))
                expected = "Last checked 7 minutes ago"
                self.assertEqual(self.label(result), f"Saved result - {expected}" if stale else expected)
                self.assertEqual(result["error"], "Provider unavailable")

    def test_extreme_aware_offset_conversion_returns_unavailable_instead_of_raising(self):
        for timestamp in ("0001-01-01T00:00:00+23:59", "9999-12-31T23:59:59-23:59"):
            for kind in ("check", "snapshot"):
                with self.subTest(timestamp=timestamp, kind=kind):
                    fields = {"checked_at": timestamp} if kind == "check" else {"generated_at": timestamp}
                    result = self.annotate(self.payload(**fields))
                    expected = "Check time unavailable" if kind == "check" else "Snapshot time unavailable"
                    self.assertEqual(self.label(result), expected)

    def test_absent_or_empty_results_remain_empty(self):
        for payload in ({"generated_at": self.generated}, {"generated_at": self.generated, "results": []}):
            with self.subTest(payload=payload):
                before = copy.deepcopy(payload)
                self.assertEqual(observations.snapshot_results(payload), [])
                self.assertEqual(payload, before)
