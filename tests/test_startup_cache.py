"""Offscreen startup/fallback checks with actual files and intercepted scheduling."""
from copy import deepcopy
import io
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch


_runtime = tempfile.TemporaryDirectory(prefix="golfhub-cached-startup-")
_previous_env = {key: os.environ.get(key) for key in ("LOCALAPPDATA", "TEMP", "TMP")}
for _key in _previous_env:
    os.environ[_key] = _runtime.name
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QDate, QElapsedTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QLabel, QPushButton

from app import shared_cache as cache
from app import qt_golfhub_app as ui
from app.qt_golfhub_app import GolfHub
from tests.qt_test_support import cleanup_qt_widgets


def tearDownModule():
    cleanup_qt_widgets()
    _runtime.cleanup()
    for key, previous in _previous_env.items():
        if previous is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = previous


class CachedStartupTests(unittest.TestCase):
    date = "2033-01-02"

    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.runtime = self.enterContext(tempfile.TemporaryDirectory(dir=_runtime.name))
        self.enterContext(patch.object(cache, "LOCAL_CACHE_DIR", Path(self.runtime) / "cache"))
        for target in ("socket.create_connection", "socket.socket.connect", "webbrowser.open",
                       "app.qt_golfhub_app.CacheWorker", "app.qt_golfhub_app.ScanWorker"):
            self.enterContext(patch(target, side_effect=AssertionError("Offline test: no workers or network")))
        self.enterContext(patch("app.qt_golfhub_app.perth_today", return_value=QDate(2033, 1, 2)))
        self.callback_errors = []
        self.enterContext(patch("sys.excepthook", side_effect=lambda *args: self.callback_errors.append(str(args[1]))))
        with patch.object(GolfHub, "show_initial_cache"):
            self.window = GolfHub()
        self.window._stop_deferred_timers()
        self.schedule = self.enterContext(patch.object(self.window._cache_search_timer, "start"))
        self.window.date.setDate(QDate(2033, 1, 2))
        self.window.set_all(False)
        next(row for row in self.window.course_rows if row.site.name == "Araluen").check.setChecked(True)
        self.path = cache.local_snapshot_path(self.date, "18")

    def tearDown(self):
        self.assertIsNone(self.window.cache_thread)
        self.assertIsNone(self.window.scan_thread)
        cleanup_qt_widgets()
        self.assertEqual(self.callback_errors, [])

    @staticmethod
    def result(**extra):
        return {"site_name": "Araluen", "url": "https://example.invalid/booking", "hole_label": "18 holes",
                "decorated_rows": [], "weather": None, "error": None, **extra}

    def snapshot(self, *results):
        return cache.make_snapshot(self.date, "18", list(results))

    def write_raw(self, payload):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(payload), encoding="utf-8")

    def headline(self):
        return self.window.results_layout.itemAt(0).widget().findChild(QLabel, "SummaryValue").text()

    def assert_startup_recovers(self, payload):
        self.write_raw(payload)
        original = self.path.read_bytes()
        self.schedule.reset_mock()
        self.window.show_initial_cache()
        self.schedule.assert_called_once_with(100)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertNotIn("SAVED CACHE", self.window.header_status.text())

    def test_invalid_course_identity_does_not_interrupt_startup_recovery(self):
        for identity in ([], {}):
            with self.subTest(identity=identity):
                self.assert_startup_recovers(self.snapshot(
                    self.result(decorated_rows=[{"time": "8:00 am", "minutes": 480, "spots": 4}]),
                    self.result(site_name=identity),
                ))

    def test_valid_shared_data_wins_over_saved_or_missing_data_when_write_fails(self):
        self.window.players.setCurrentText("4")
        previous = self.snapshot(self.result(decorated_rows=[{"time": "8:00 am", "minutes": 480, "spots": 2}]))
        fresh = self.snapshot(self.result(decorated_rows=[{"time": "9:00 am", "minutes": 540, "spots": 4}]))
        for saved in (True, False):
            with self.subTest(saved=saved):
                if saved:
                    self.write_raw(previous)
                else:
                    self.path.unlink(missing_ok=True)
                original = self.path.read_bytes() if saved else None
                with (
                    patch.object(cache, "_cache_base_url", return_value="https://example.invalid/cache"),
                    patch.object(cache.urllib.request, "urlopen", return_value=io.BytesIO(json.dumps(fresh).encode())),
                    patch.object(Path, "write_text", side_effect=OSError("Synthetic disk full")),
                ):
                    fetched = cache.fetch_shared_snapshot(self.date, "18")
                self.window.context = self.window.params()
                with patch.object(self.window, "search_live") as live:
                    self.window.cache_finished({self.date: fetched})
                live.assert_not_called()
                self.assertEqual(self.headline(), "1 matching time")
                self.assertTrue(self.window.header_status.text().startswith("SHARED CACHE /"))
                self.assertEqual(self.window.last_results, fresh["results"])
                self.assertEqual(self.path.read_bytes() if self.path.exists() else None, original)

    def test_multiday_shared_results_remain_loaded_when_local_writes_fail(self):
        self.window.players.setCurrentText("4")
        self.window.date.set_dates([QDate(2033, 1, 2), QDate(2033, 1, 4)])
        previous = self.snapshot(self.result(decorated_rows=[{"time": "8:00 am", "minutes": 480, "spots": 2}]))
        self.write_raw(previous)
        original = self.path.read_bytes()
        fresh = {date: cache.make_snapshot(date, "18", [self.result(
            decorated_rows=[{"time": "9:00 am", "minutes": 540, "spots": 4}])])
                 for date in (self.date, "2033-01-04")}
        with (
            patch.object(cache, "_cache_base_url", return_value="https://example.invalid/cache"),
            patch.object(cache.urllib.request, "urlopen", side_effect=[io.BytesIO(json.dumps(p).encode()) for p in fresh.values()]),
            patch.object(Path, "write_text", side_effect=OSError("Synthetic disk full")),
        ):
            fetched = {date: cache.fetch_shared_snapshot(date, "18") for date in fresh}
        self.window.context = self.window.params()
        with patch.object(self.window, "search_live") as live:
            self.window.cache_finished(fetched)
        live.assert_not_called()
        self.assertEqual(self.headline(), "2 matching times across 2 days")
        self.assertEqual(self.window.header_status.text(), "SHARED CACHE / 2 OF 2 DAYS")
        self.assertEqual(self.path.read_bytes(), original)
        self.assertFalse(cache.local_snapshot_path("2033-01-04", "18").exists())

    def test_nonobject_saved_results_do_not_abort_scheduled_shared_check(self):
        for invalid in (None, "course record"):
            with self.subTest(record=invalid):
                self.assert_startup_recovers({**self.snapshot(), "results": [invalid]})

    def test_malformed_saved_rows_do_not_abort_scheduled_shared_check(self):
        for invalid in ({"minutes": 540}, [None], ["row record"]):
            with self.subTest(rows=invalid):
                self.assert_startup_recovers(self.snapshot(self.result(decorated_rows=invalid)))

    def test_valid_saved_states_render_before_scheduled_refresh(self):
        cases = [
            ([], "Availability incomplete"),
            ([self.result(decorated_rows=None)], "0 matching times"),
            ([self.result(error="Provider unavailable")], "Availability incomplete"),
            ([self.result(decorated_rows=[{"time": "9:00 am", "minutes": 540, "spots": 4}])], "1 matching time"),
        ]
        for results, expected in cases:
            with self.subTest(results=results):
                self.write_raw(self.snapshot(*results))
                self.schedule.reset_mock()
                self.window.show_initial_cache()
                self.schedule.assert_called_once_with(100)
                self.assertEqual(self.headline(), expected)
                self.assertTrue(self.window.header_status.text().startswith("SAVED CACHE /"))
                self.assertEqual(self.window.context["date"], self.date)

    def test_absent_or_invalid_json_cache_still_schedules_shared_check(self):
        self.window.show_initial_cache()
        self.schedule.assert_called_once_with(100)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("{unfinished", encoding="utf-8")
        self.schedule.reset_mock()
        self.window.show_initial_cache()
        self.schedule.assert_called_once_with(100)
        self.assertEqual(self.path.read_text(encoding="utf-8"), "{unfinished")

    def test_invalid_download_falls_back_to_existing_saved_result_without_live_worker(self):
        valid = self.snapshot(self.result(decorated_rows=[{"time": "9:00 am", "minutes": 540, "spots": 4}]))
        cache.save_local_snapshot(valid)
        original = self.path.read_bytes()
        invalid = {**valid, "results": [None]}
        with (
            patch.object(cache, "_cache_base_url", return_value="https://example.invalid/cache"),
            patch.object(cache.urllib.request, "urlopen", return_value=io.BytesIO(json.dumps(invalid).encode())),
        ):
            fetched = cache.fetch_shared_snapshot(self.date, "18")
        self.window.context = self.window.params()
        with patch.object(self.window, "search_live", side_effect=AssertionError("Saved fallback must avoid live search")):
            self.window.cache_finished({self.date: fetched})
        self.assertEqual(self.headline(), "1 matching time")
        self.assertTrue(self.window.header_status.text().startswith("SAVED CACHE /"))
        self.assertEqual(self.path.read_bytes(), original)

    def test_live_subset_save_keeps_other_course_for_later_offline_filter(self):
        now = datetime.now(timezone.utc)
        old = (now - timedelta(hours=2, seconds=10)).isoformat()
        maylands = self.result(site_name="Maylands", checked_at=old,
                               decorated_rows=[{"time": "8:00 am", "minutes": 480, "spots": 4,
                                                "source_url": f"https://example.invalid/Maylands?date={self.date}&holes=18"},
                                               {"time": "11:00 am", "minutes": 660, "spots": 1}])
        previous = self.snapshot(self.result(checked_at=old), maylands)
        self.write_raw(previous)
        self.window.players.setCurrentText("4")
        self.window.context = self.window.params()
        fresh = self.result(decorated_rows=[{"time": "9:00 am", "minutes": 540, "spots": 4}])
        original_fresh = deepcopy(fresh)
        self.window.scan_finished([fresh], False)
        self.assertEqual(self.window.last_results, [original_fresh])
        self.assertEqual(self.headline(), "1 matching time")
        self.assertEqual(self.window.header_status.text(), "LIVE RESULTS / UPDATED NOW")
        saved = cache.load_local_snapshot(self.date, "18")
        retained = next(result for result in saved["results"] if result["site_name"] == "Maylands")
        self.assertEqual(retained, maylands)
        self.assertEqual(len(retained["decorated_rows"]), 2)
        self.window.set_all(False)
        next(row for row in self.window.course_rows if row.site.name == "Maylands").check.setChecked(True)
        self.window.context = self.window.params()
        saved_bytes = self.path.read_bytes()
        with patch.object(self.window, "search_live", side_effect=AssertionError("Saved rows must avoid live recovery")):
            self.window.cache_finished({self.date: None})
        self.assertEqual(self.headline(), "1 matching time")
        self.assertTrue(self.window.header_status.text().startswith("SAVED CACHE /"))
        card = next(card for card in self.window.results_body.findChildren(ui.ResultCard)
                    if card.result["site_name"] == "Maylands")
        self.assertEqual([row["minutes"] for row in card.rows], [480])
        self.assertIn("Last checked 2 hours ago", [label.text() for label in card.findChildren(QLabel)])
        self.assertEqual(self.path.read_bytes(), saved_bytes)
        self.assertEqual(fresh, original_fresh)

    def test_unknown_carried_age_keeps_fresh_results_and_honest_age_after_reload(self):
        previous = self.snapshot(self.result(site_name="Maylands",
                                             decorated_rows=[{"time": "8:00 am", "minutes": 480, "spots": 4}]))
        previous["generated_at"] = None
        self.write_raw(previous)
        original = deepcopy(previous)
        self.window.context = self.window.params()
        fresh = self.result(decorated_rows=[{"time": "9:00 am", "minutes": 540, "spots": 4}])
        original_fresh = deepcopy(fresh)
        self.window.scan_finished([fresh], False)
        saved = cache.load_local_snapshot(self.date, "18")
        courses = {result["site_name"]: result for result in saved["results"]}
        self.assertEqual(courses["Araluen"]["decorated_rows"], fresh["decorated_rows"])
        self.assertTrue(courses["Araluen"].get("checked_at"))
        self.assertEqual(courses["Maylands"], dict(previous["results"][0], checked_at=None))
        self.assertEqual(self.window.last_results, [fresh])
        self.assertEqual(self.headline(), "1 matching time")
        self.assertEqual(self.window.header_status.text(), "LIVE RESULTS / UPDATED NOW")
        self.assertEqual(previous, original)
        self.assertEqual(fresh, original_fresh)
        self.window.context["sites"].append(next(site for site in self.window.sites if site.name == "Maylands"))
        saved_bytes = self.path.read_bytes()
        with patch.object(self.window, "search_live", side_effect=AssertionError("Saved observations remain usable")):
            self.window.cache_finished({self.date: None})
        cards = {card.result["site_name"]: card for card in self.window.results_body.findChildren(ui.ResultCard)}
        self.assertEqual([row["minutes"] for row in cards["Araluen"].rows], [540])
        self.assertEqual([row["minutes"] for row in cards["Maylands"].rows], [480])
        self.assertIn("Last checked less than a minute ago", [label.text() for label in cards["Araluen"].findChildren(QLabel)])
        self.assertIn("Snapshot time unavailable", [label.text() for label in cards["Maylands"].findChildren(QLabel)])
        self.assertEqual(self.headline(), "2 matching times")
        self.assertEqual(self.window.header_status.text(), "SAVED CACHE / SAVED EARLIER")
        self.assertEqual(self.path.read_bytes(), saved_bytes)

    def test_current_live_empty_result_does_not_revive_future_rows_on_offline_reload(self):
        now = datetime.now(timezone.utc)
        future = (now + timedelta(hours=2)).isoformat()
        old = (now - timedelta(hours=2)).isoformat()
        other = self.result(site_name="Maylands", checked_at=old,
                            decorated_rows=[{"time": "8:00 am", "minutes": 480, "spots": 4}])
        self.write_raw(self.snapshot(self.result(checked_at=future,
                                                 decorated_rows=[{"time": "9:00 am", "minutes": 540, "spots": 4}]), other))
        self.window.context = self.window.params()
        fresh = self.result(decorated_rows=[])
        with patch.object(cache, "datetime", wraps=datetime) as clock:
            clock.now.return_value = now
            self.window.scan_finished([fresh], False)
        self.assertEqual(self.window.last_results, [fresh])
        self.assertEqual(self.headline(), "0 matching times")
        saved = cache.load_local_snapshot(self.date, "18")
        courses = {result["site_name"]: result for result in saved["results"]}
        self.assertEqual(courses["Araluen"], dict(fresh, checked_at=saved["generated_at"]))
        self.assertEqual(courses["Maylands"], other)
        saved_bytes = self.path.read_bytes()
        with patch.object(self.window, "search_live", side_effect=AssertionError("Checked empty cache must avoid live recovery")):
            self.window.cache_finished({self.date: None})
        self.assertEqual(self.headline(), "0 matching times")
        self.assertTrue(self.window.header_status.text().startswith("SAVED CACHE /"))
        self.assertEqual(self.path.read_bytes(), saved_bytes)

    def test_failed_refresh_keeps_future_observation_until_successful_current_retry(self):
        now = datetime.now(timezone.utc)
        future = (now + timedelta(hours=2)).isoformat()
        prior = self.result(checked_at=future,
                            decorated_rows=[{"time": "9:00 am", "minutes": 540, "spots": 4}])
        self.write_raw(self.snapshot(prior))
        self.window.context = self.window.params()
        failure = self.result(error="Provider timeout", decorated_rows=[])
        with patch.object(cache, "datetime", wraps=datetime) as clock:
            clock.now.return_value = now
            self.window.scan_finished([failure], False)
        failed_save = cache.load_local_snapshot(self.date, "18")
        self.assertEqual(failed_save["results"], [dict(prior, stale=True, stale_reason="Provider timeout",
                                                      last_refresh_attempt_at=failed_save["generated_at"])])
        with patch.object(self.window, "search_live", side_effect=AssertionError("Saved fallback must avoid live recovery")):
            self.window.cache_finished({self.date: None})
        self.assertEqual(self.headline(), "1 matching time")
        self.assertIn("Saved result - Check time is in the future",
                      [label.text() for label in self.window.results_body.findChildren(QLabel)])
        fresh = self.result(decorated_rows=[{"time": "10:00 am", "minutes": 600, "spots": 4}])
        with patch.object(cache, "datetime", wraps=datetime) as clock:
            clock.now.return_value = now
            self.window.scan_finished([fresh], False)
        self.assertEqual(self.window.last_results, [fresh])
        saved = cache.load_local_snapshot(self.date, "18")
        self.assertEqual(saved["results"], [dict(fresh, checked_at=saved["generated_at"])])
        with patch.object(self.window, "search_live", side_effect=AssertionError("Fresh saved rows must avoid live recovery")):
            self.window.cache_finished({self.date: None})
        card = next(card for card in self.window.results_body.findChildren(ui.ResultCard)
                    if card.result["site_name"] == "Araluen")
        self.assertEqual([row["minutes"] for row in card.rows], [600])


class StartupSearchSchedulingTests(unittest.TestCase):
    """Accepted searches supersede startup work without changing other timers."""

    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.runtime = self.enterContext(tempfile.TemporaryDirectory(dir=_runtime.name))
        self.enterContext(patch.object(cache, "LOCAL_CACHE_DIR", Path(self.runtime) / "cache"))
        for target in ("socket.create_connection", "socket.socket.connect", "socket.socket.connect_ex",
                       "socket.getaddrinfo", "webbrowser.open", "app.qt_golfhub_app.fetch_site_result",
                       "app.course_results.get_weather_for_date", "app.qt_golfhub_app.BookingAssistDialog",
                       "app.qt_golfhub_app.ScanWorker.run", "app.qt_golfhub_app.CacheWorker.run"):
            self.enterContext(patch(target, side_effect=AssertionError("Offline startup scheduling test")))
        self.enterContext(patch.object(ui, "perth_today", return_value=QDate(2033, 1, 2)))
        self.enterContext(patch.object(ui.QMessageBox, "information"))
        self.enterContext(patch.object(ui.QMessageBox, "exec"))
        self.save = self.enterContext(patch.object(ui, "save_local_snapshot"))
        self.callbacks, self.threads, self.workers = [], [], []
        self.enterContext(patch("sys.excepthook", side_effect=lambda *a: self.callbacks.append(str(a[1]))))

        def thread_factory():
            thread = MagicMock()
            thread.isRunning.return_value = True
            thread.wait.return_value = True
            self.threads.append(thread)
            return thread

        def worker_factory(worker_type):
            def create(*args, **kwargs):
                worker = worker_type(*args, **kwargs)
                self.workers.append(worker)
                return worker
            return create

        self.enterContext(patch.object(ui, "QThread", side_effect=thread_factory))
        for name in ("CacheWorker", "ScanWorker"):
            worker_type = getattr(ui, name)
            self.enterContext(patch.object(worker_type, "moveToThread"))
            self.enterContext(patch.object(ui, name, side_effect=worker_factory(worker_type)))
        self.window = GolfHub()
        self.window.set_all(False)
        self.course = next(row for row in self.window.course_rows if row.site.name == "Araluen")
        self.course.check.setChecked(True)
        self.controls("2033-01-03", "18", 4)
        self.saved = cache.make_snapshot("2033-01-03", "18", [self.result()])
        self.path = cache.save_local_snapshot(self.saved)
        self.saved_bytes = self.path.read_bytes()

    def tearDown(self):
        # Workers/signals are real QObjects; no native thread/body ever runs.
        # Release inert owners before closing, so the production close guard
        # does not intentionally keep this test window alive.
        self.window.scan_thread = self.window.scan_worker = None
        self.window.cache_thread = self.window.cache_worker = None
        self.window._closing = False
        self.window._stop_deferred_timers()
        for worker in self.workers:
            worker.deleteLater()
        cleanup_qt_widgets()
        self.assertEqual(self.callbacks, [], "Qt callbacks must not raise")
        self.assertEqual(self.path.read_bytes(), self.saved_bytes)

    def controls(self, date, holes, players):
        self.window.date.set_dates([QDate.fromString(date, "yyyy-MM-dd")])
        (self.window.holes9 if holes == "9" else self.window.holes18).setChecked(True)
        self.window.players.setCurrentText(str(players))
        self.window.time_preset.setCurrentText("Any time")

    @staticmethod
    def result():
        return {"site_name": "Araluen", "url": "https://example.invalid/2033-01-03/18",
                "hole_label": "18 holes", "error": None, "weather": None,
                "decorated_rows": [{"time": "9:00 am", "minutes": 540, "spots": 4}]}

    def start_saved_phase(self):
        self.window._initial_cache_timer.stop()
        self.window.show_initial_cache()
        self.assertTrue(self.window.header_status.text().startswith("SAVED CACHE /"))
        self.assertTrue(self.window._cache_search_timer.isActive())
        self.assertEqual(self.window._cache_search_timer.interval(), 100)

    def allow_startup_deadline(self):
        # Wait for the owned 0/100ms timers to fire or be cancelled. Initial
        # saved-result layout can take time before the 100ms timer is started.
        elapsed = QElapsedTimer()
        elapsed.start()
        def startup_pending():
            return self.window._initial_cache_timer.isActive() or self.window._cache_search_timer.isActive()
        while startup_pending() and elapsed.elapsed() < 1000:
            QTest.qWait(10)
        self.assertFalse(startup_pending(), "Deferred startup must complete or be cancelled within one second")
        self.app.processEvents()
        self.assertEqual(self.callbacks, [])

    def assert_live_context_survives_startup(self):
        scroll_pending = self.window._scroll_timer.isActive()
        self.window.live_button.click()
        worker = self.window.scan_worker
        self.assertIsNotNone(worker)
        self.window.scan_thread.start.assert_called_once()
        self.assertTrue(self.window._perth_date_timer.isActive())
        self.assertEqual(self.window._scroll_timer.isActive(), scroll_pending)
        self.controls("2033-01-04", "9", 1)
        self.allow_startup_deadline()
        worker.finished.emit([self.result()], False)
        self.save.assert_called_once()
        payload = self.save.call_args.args[0]
        self.assertEqual((payload["date"], payload["holes"]), ("2033-01-03", "18"))
        self.assertEqual(payload["results"], [dict(self.result(), checked_at=payload["generated_at"])])
        self.assertEqual((self.window.context["date"], self.window.context["holes"], self.window.context["players"]),
                         ("2033-01-03", "18", 4))
        self.assertEqual(len(self.threads), 1)
        self.assertIsNone(self.window.cache_thread)
        book = next(b for b in self.window.results_body.findChildren(QPushButton) if b.text() == "BOOK")
        self.assertIn("3 January 2033", book.accessibleName())
        self.assertNotIn("4 January 2033", book.accessibleName())

    def assert_find_context_survives_startup(self):
        self.window.search_button.click()
        worker = self.window.cache_worker
        self.assertIsNotNone(worker)
        self.window.cache_thread.start.assert_called_once()
        self.assertTrue(self.window._perth_date_timer.isActive())
        self.controls("2033-01-04", "9", 1)
        self.allow_startup_deadline()
        self.assertIsNone(self.window._pending_cache_context, "Unsubmitted edits must not become a queued search")
        worker.finished.emit({"2033-01-03": self.saved})
        self.assertEqual(self.window.context["date"], "2033-01-03")
        self.assertEqual(self.window.context["holes"], "18")
        self.assertEqual(self.window.last_results, self.saved["results"])
        self.assertEqual(len(self.threads), 1)
        self.save.assert_not_called()

    def test_live_before_initial_callback_keeps_submitted_save_and_booking_context(self):
        self.assertTrue(self.window._initial_cache_timer.isActive())
        self.assert_live_context_survives_startup()

    def test_live_after_saved_startup_keeps_submitted_save_and_booking_context(self):
        self.start_saved_phase()
        self.assertTrue(self.window._scroll_timer.isActive())
        self.assert_live_context_survives_startup()

    def test_find_before_initial_callback_does_not_queue_unsubmitted_edits(self):
        self.assertTrue(self.window._initial_cache_timer.isActive())
        self.assert_find_context_survives_startup()

    def test_find_after_saved_startup_does_not_queue_unsubmitted_edits(self):
        self.start_saved_phase()
        self.assert_find_context_survives_startup()

    def test_explicit_queued_find_survives_later_startup_deadline(self):
        self.start_saved_phase()
        self.window._start_cache_search(self.window.params())
        old_worker = self.window.cache_worker
        self.controls("2033-01-04", "9", 1)
        self.window.search_button.click()
        self.controls("2033-01-05", "18", 4)
        self.allow_startup_deadline()
        self.assertEqual((self.window._pending_cache_context["date"], self.window._pending_cache_context["holes"]),
                         ("2033-01-04", "9"))
        old_worker.finished.emit({"2033-01-03": self.saved})
        self.window.cache_thread_done()
        self.assertEqual((self.window.context["date"], self.window.context["holes"], self.window.context["players"]),
                         ("2033-01-04", "9", 1))
        self.assertEqual(len(self.threads), 2)
        for thread in self.threads:
            thread.start.assert_called_once()
        self.assertIsNone(self.window._pending_cache_context)

    def test_uninterrupted_startup_renders_saved_data_and_starts_one_shared_search(self):
        with patch.object(self.window, "render_snapshot", wraps=self.window.render_snapshot) as render:
            self.allow_startup_deadline()
        self.assertGreaterEqual(render.call_count, 1)
        self.assertEqual(render.call_args_list[0].args, (self.saved, "Saved on this device"))
        self.assertEqual(len(self.threads), 1)
        self.window.cache_thread.start.assert_called_once()
        self.assertIsNone(self.window.scan_thread)
        self.assertEqual((self.window.context["date"], self.window.context["holes"]), ("2033-01-03", "18"))
        self.window.cache_worker.finished.emit({"2033-01-03": self.saved})
        self.assertEqual(self.window.last_results, self.saved["results"])
        self.assertTrue(self.window.header_status.text().startswith("SHARED CACHE /"))
        self.assertTrue(self.window._perth_date_timer.isActive())
        self.save.assert_not_called()

    def test_invalid_and_refused_requests_preserve_scheduled_startup(self):
        def assert_timers_unchanged(initial, shared):
            self.assertEqual(self.window._initial_cache_timer.isActive(), initial)
            self.assertEqual(self.window._cache_search_timer.isActive(), shared)
            self.assertEqual(self.threads, [])

        for phase in ("initial", "shared"):
            with self.subTest(phase=phase):
                if phase == "shared":
                    self.start_saved_phase()
                expected = (phase == "initial", phase == "shared")
                self.course.check.setChecked(False)
                self.window.search_cache()
                self.window.search_live()
                assert_timers_unchanged(*expected)
                self.course.check.setChecked(True)
                self.window.time_preset.setCurrentText("Custom range")
                self.window.time_from.setCurrentText("3:00 pm")
                self.window.time_to.setCurrentText("9:00 am")
                self.window.search_cache()
                self.window.search_live()
                assert_timers_unchanged(*expected)
                self.window.time_preset.setCurrentText("Any time")
                self.window.date.set_dates([QDate(2033, 1, 3), QDate(2033, 1, 4)])
                self.window.search_live()
                assert_timers_unchanged(*expected)
                self.window.date.set_dates([QDate(2033, 1, 3)])
                self.window.scan_thread = MagicMock()
                self.window.search_live()
                assert_timers_unchanged(*expected)
                self.window.scan_thread = None
                self.window._closing = True
                self.window.search_cache()
                self.window.search_live()
                assert_timers_unchanged(*expected)
                self.window._closing = False
        self.allow_startup_deadline()
        self.assertEqual(len(self.threads), 1)
        self.assertIsNotNone(self.window.cache_worker)

    def test_close_before_initial_callback_prevents_startup_work(self):
        self.assertTrue(self.window._initial_cache_timer.isActive())
        self.window.close()
        self.allow_startup_deadline()
        self.assertEqual(self.threads, [])
        self.assertIsNone(self.window.cache_worker)
        self.assertIsNone(self.window.scan_worker)
        self.assertFalse(self.window._initial_cache_timer.isActive())
        self.assertFalse(self.window._cache_search_timer.isActive())
        self.save.assert_not_called()


class CacheAgeMetadataTests(unittest.TestCase):
    """Unknown optional timestamp metadata must not block usable cache rows."""

    date = "2033-01-02"
    now = datetime(2033, 1, 2, 12, 0, tzinfo=timezone.utc)

    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        runtime = self.enterContext(tempfile.TemporaryDirectory(dir=_runtime.name))
        self.enterContext(patch.object(cache, "LOCAL_CACHE_DIR", Path(runtime) / "cache"))
        for target in (
            "socket.create_connection", "socket.socket.connect", "socket.socket.connect_ex",
            "socket.getaddrinfo", "webbrowser.open", "app.qt_golfhub_app.CacheWorker",
            "app.qt_golfhub_app.ScanWorker", "app.qt_golfhub_app.BookingAssistDialog",
            "app.qt_golfhub_app.fetch_site_result", "app.course_results.get_weather_for_date",
            "app.qt_golfhub_app.save_local_snapshot",
        ):
            self.enterContext(patch(target, side_effect=AssertionError("Offline cache-age test")))
        self.clock = self.enterContext(patch.object(cache, "datetime", wraps=datetime))
        self.clock.now.return_value = self.now
        self.enterContext(patch.object(ui, "perth_today", return_value=QDate(2033, 1, 2)))
        self.callback_errors = []
        self.enterContext(patch("sys.excepthook", side_effect=lambda *args: self.callback_errors.append(str(args[1]))))
        self.messages = [self.enterContext(patch.object(ui.QMessageBox, name))
                         for name in ("information", "warning", "critical", "exec")]
        self.window = None

    def tearDown(self):
        if self.window is not None:
            self.assertIsNone(self.window.cache_thread)
            self.assertIsNone(self.window.scan_thread)
        cleanup_qt_widgets()
        self.assertEqual(self.callback_errors, [])
        for message in self.messages:
            message.assert_not_called()

    def make_window(self):
        with patch.object(GolfHub, "show_initial_cache"):
            self.window = GolfHub()
        self.window._stop_deferred_timers()
        self.window.date.set_dates([QDate(2033, 1, 2)])
        self.window.set_all(False)
        next(row for row in self.window.course_rows if row.site.name == "Araluen").check.setChecked(True)
        self.window.players.setCurrentText("4")
        self.window.context = self.window.params()
        self.schedule = self.enterContext(patch.object(self.window._cache_search_timer, "start"))

    def payload(self, date=None):
        date = date or self.date
        return cache.make_snapshot(date, "18", [{
            "site_name": "Araluen", "url": f"https://example.invalid/booking?date={date}&holes=18",
            "hole_label": "18 holes", "weather": None, "error": None,
            "decorated_rows": [{"time": "9:00 am", "minutes": 540, "spots": 4}],
        }])

    def headline(self):
        return self.window.results_body.findChild(QLabel, "SummaryValue").text()

    def test_nonstring_json_timestamp_values_use_unknown_age_without_mutation(self):
        for value in (None, False, 0, 0.0, [], {}, True, 1, 1.5, ["timestamp"], {"epoch": 1}):
            with self.subTest(timestamp=value):
                original = json.dumps(value, sort_keys=True)
                self.assertEqual(cache.cache_age_label(value), "saved earlier")
                self.assertEqual(json.dumps(value, sort_keys=True), original)

    def test_aware_iso_and_existing_invalid_string_age_behaviour_is_preserved(self):
        cases = [
            ("2033-01-02T11:58:00+00:00", "2 minutes ago"),
            ("2033-01-02T11:58:00Z", "2 minutes ago"),
            ("2033-01-02T19:58:00+08:00", "2 minutes ago"),
            ("2033-01-02T11:59:30+00:00", "less than a minute ago"),
            ("2033-01-02T10:00:00+00:00", "2 hours ago"),
            ("2033-01-02T12:01:00+00:00", "less than a minute ago"),
            ("", "saved earlier"), ("not an ISO timestamp", "saved earlier"),
            ("2033-02-31T12:00:00Z", "saved earlier"),
        ]
        for value, expected in cases:
            with self.subTest(timestamp=value):
                self.assertEqual(cache.cache_age_label(value), expected)
        # Preserve the existing host-local interpretation; do not assign UTC to naive input.
        local_naive = (self.now.astimezone() - timedelta(minutes=2)).replace(tzinfo=None).isoformat()
        self.assertEqual(cache.cache_age_label(local_naive), "2 minutes ago")

    def test_saved_file_unknown_age_retains_rows_and_schedules_shared_refresh(self):
        self.make_window()
        path = cache.local_snapshot_path(self.date, "18")
        for value in (1, True, ["timestamp"], {"epoch": 1}, None, "invalid timestamp"):
            with self.subTest(timestamp=value):
                payload = self.payload()
                payload["generated_at"] = value
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(payload), encoding="utf-8")
                original = path.read_bytes()
                self.schedule.reset_mock()
                self.window.show_initial_cache()
                self.schedule.assert_called_once_with(100)
                self.assertEqual(self.headline(), "1 matching time")
                self.assertEqual(self.window.last_results, payload["results"])
                self.assertEqual(self.window.header_status.text(), "SAVED CACHE / SAVED EARLIER")
                self.assertEqual(path.read_bytes(), original)
                self.assertEqual(cache.load_local_snapshot(self.date, "18"), payload)

    def test_downloaded_single_day_unknown_age_stays_shared_and_preserves_saved_bytes(self):
        self.make_window()
        payload = self.payload()
        payload["generated_at"] = {"epoch": 1}
        wire = json.dumps(payload).encode()
        with (
            patch.object(cache, "_cache_base_url", return_value="https://example.invalid/cache"),
            patch.object(cache.urllib.request, "urlopen", return_value=io.BytesIO(wire)) as download,
        ):
            fetched = cache.fetch_shared_snapshot(self.date, "18")
        download.assert_called_once()
        self.assertEqual(fetched, payload)
        self.assertIs(cache.validate_snapshot(fetched, self.date, "18"), fetched)
        path = cache.local_snapshot_path(self.date, "18")
        saved = path.read_bytes()
        self.assertEqual(json.loads(saved), payload)
        with patch.object(self.window, "search_live", side_effect=AssertionError("Usable rows must not trigger live recovery")):
            self.window.cache_finished({self.date: fetched})
        self.assertEqual(self.headline(), "1 matching time")
        self.assertEqual(self.window.header_status.text(), "SHARED CACHE / SAVED EARLIER")
        self.assertEqual(self.window.last_results, payload["results"])
        self.assertEqual(fetched, payload)
        self.assertEqual(path.read_bytes(), saved)

    def test_mixed_date_metadata_keeps_loaded_counts_and_lazy_submitted_context(self):
        self.make_window()
        dates = [self.date, "2033-01-04", "2033-01-06", "2033-01-08"]
        self.window.date.set_dates([QDate.fromString(date, "yyyy-MM-dd") for date in dates])
        self.window.context = self.window.params()
        submitted = dict(self.window.context, sites=list(self.window.context["sites"]),
                         dates=list(self.window.context["dates"]))
        snapshots = {date: self.payload(date) for date in dates[:3]}
        snapshots[dates[0]]["generated_at"] = "2033-01-02T11:58:00Z"
        snapshots[dates[1]]["generated_at"] = ["timestamp"]
        del snapshots[dates[2]]["generated_at"]
        before = json.dumps(snapshots, sort_keys=True)
        saved = {}
        for date, payload in snapshots.items():
            path = cache.save_local_snapshot(payload)
            saved[path] = path.read_bytes()
        with patch.object(self.window, "search_live", side_effect=AssertionError("No multi-date live fallback")):
            self.window.cache_finished(snapshots)
        self.assertEqual(self.headline(), "3 matching times across 3 loaded days")
        self.assertEqual(self.window.header_status.text(), "SHARED CACHE / 3 OF 4 DAYS")
        self.assertFalse(self.window.day_sections[1]._built)
        self.assertFalse(self.window.day_sections[2]._built)
        self.window.context = dict(self.window.context, date="2033-01-09", dates=["2033-01-09"],
                                   holes="9", players=1, **{"from": 720, "to": 1080})
        for index in (1, 2):
            section = self.window.day_sections[index]
            with patch.object(self.window, "open_tee_time") as handoff:
                section.set_expanded(True)
                labels = [label.text() for label in section.findChildren(QLabel)]
                self.assertTrue(any("saved earlier" in text for text in labels))
                books = [button for button in section.findChildren(QPushButton) if button.text() == "BOOK"]
                self.assertEqual(len(books), 1)
                self.assertIn(QDate.fromString(dates[index], "yyyy-MM-dd").toString("d MMMM yyyy"),
                              books[0].accessibleName())
                books[0].click()
            handoff.assert_called_once()
            context = handoff.call_args.kwargs["context"]
            self.assertEqual(context, submitted)
            result, row = handoff.call_args.args
            self.assertEqual(result, snapshots[dates[index]]["results"][0])
            self.assertEqual(result["url"], f"https://example.invalid/booking?date={dates[index]}&holes=18")
            self.assertEqual(row, result["decorated_rows"][0])
        missing = self.window.day_sections[3]
        missing.set_expanded(True)
        self.assertIn("Availability not checked", missing.toggle.text())
        self.assertFalse(any(b.text() == "BOOK" for b in missing.findChildren(QPushButton)))
        self.assertEqual(json.dumps(snapshots, sort_keys=True), before)
        for path, original in saved.items():
            self.assertEqual(path.read_bytes(), original)
        self.assertFalse(cache.local_snapshot_path(dates[3], "18").exists())


    def observation_card_texts(self, course="Araluen", parent=None):
        self.window.show()
        self.app.processEvents()
        parent = parent or self.window.results_body
        card = next(card for card in parent.findChildren(ui.ResultCard)
                    if card.result.get("site_name") == course)
        return card, [label.text() for label in card.findChildren(QLabel) if label.isVisible()]

    def test_cached_course_labels_distinguish_old_observation_from_fresh_snapshot(self):
        self.make_window()
        next(row for row in self.window.course_rows if row.site.name == "Maylands").check.setChecked(True)
        self.window.context = self.window.params()
        now = datetime.now(timezone.utc)
        recent = (now - timedelta(seconds=30)).isoformat()
        old = (now - timedelta(hours=2, seconds=10)).isoformat()
        payload = self.payload()
        payload["generated_at"] = recent
        payload["results"][0]["checked_at"] = recent
        second = deepcopy(payload["results"][0])
        second.update(site_name="Maylands", checked_at=old)
        second["decorated_rows"] = [{"time": "8:00 am", "minutes": 480, "spots": 4}]
        payload["results"].append(second)
        before = deepcopy(payload)
        self.window.render_snapshot(payload, "Shared cache")
        araluen, fresh_labels = self.observation_card_texts()
        maylands, old_labels = self.observation_card_texts("Maylands")
        self.assertIn("Last checked less than a minute ago", fresh_labels)
        self.assertIn("Last checked 2 hours ago", old_labels)
        self.assertNotIn("Last checked less than a minute ago", old_labels)
        self.assertEqual(self.headline(), "2 matching times")
        self.assertEqual([row["minutes"] for row in araluen.rows + maylands.rows], [540, 480])
        self.assertEqual(self.window.last_results, before["results"])
        self.assertEqual(payload, before)

    def test_lazy_day_keeps_observation_label_and_dated_booking_after_pending_edits(self):
        self.make_window()
        dates = [self.date, "2033-01-04"]
        self.window.date.set_dates([QDate.fromString(date, "yyyy-MM-dd") for date in dates])
        self.window.context = self.window.params()
        submitted = deepcopy(self.window.context)
        now = datetime.now(timezone.utc)
        snapshots = {date: self.payload(date) for date in dates}
        for index, payload in enumerate(snapshots.values()):
            payload["generated_at"] = (now - timedelta(seconds=30)).isoformat()
            payload["results"][0]["checked_at"] = (
                now - (timedelta(seconds=30) if index == 0 else timedelta(hours=2, seconds=10))
            ).isoformat()
            payload["results"][0]["decorated_rows"][0]["source_url"] = (
                f"https://example.invalid/row?date={dates[index]}&holes=18"
            )
        before = deepcopy(snapshots)
        self.window.render_snapshot_batch(snapshots, {dates[0]: "Shared cache", dates[1]: "Saved on this device"})
        self.assertFalse(self.window.day_sections[1]._built)
        self.window.date.setDate(QDate(2033, 1, 9))
        self.window.holes9.setChecked(True)
        self.window.players.setCurrentText("Any")
        self.window.time_preset.setCurrentText("Afternoon")
        self.assertEqual(self.window.context, submitted)
        later = self.window.day_sections[1]
        with patch.object(self.window, "open_tee_time") as handoff:
            later.set_expanded(True)
            card, labels = self.observation_card_texts(parent=later)
            self.assertIn("Last checked 2 hours ago", labels)
            self.assertEqual(card.rows, before[dates[1]]["results"][0]["decorated_rows"])
            books = [button for button in card.findChildren(QPushButton) if button.text() == "BOOK"]
            self.assertEqual(len(books), 1)
            self.assertIn("4 January 2033", books[0].accessibleName())
            self.assertIn("18 holes", books[0].accessibleName())
            books[0].click()
        handoff.assert_called_once()
        self.assertEqual(handoff.call_args.kwargs["context"], submitted)
        result, row = handoff.call_args.args
        self.assertEqual(result, before[dates[1]]["results"][0])
        self.assertEqual(row["source_url"], "https://example.invalid/row?date=2033-01-04&holes=18")
        self.assertEqual(self.headline(), "2 matching times across 2 days")
        self.assertEqual(len(self.window.results_body.findChildren(ui.TeeTimeCard)), 2)
        self.assertEqual(snapshots, before)

    def test_invalid_naive_and_future_check_times_never_look_fresh(self):
        self.make_window()
        cases = [
            (True, "Check time unavailable"),
            (23, "Check time unavailable"),
            (["timestamp"], "Check time unavailable"),
            ({"epoch": 1}, "Check time unavailable"),
            ("invalid timestamp", "Check time unavailable"),
            ("2033-01-02T10:00:00", "Check time unavailable"),
            ("9999-12-30T10:00:00+00:00", "Check time is in the future"),
        ]
        for checked_at, expected in cases:
            with self.subTest(checked_at=checked_at):
                payload = self.payload()
                payload["generated_at"] = (datetime.now(timezone.utc) - timedelta(seconds=30)).isoformat()
                payload["results"][0]["checked_at"] = checked_at
                before = deepcopy(payload)
                self.window.render_snapshot(payload, "Shared cache")
                card, labels = self.observation_card_texts()
                self.assertIn(expected, labels)
                self.assertNotIn("Last checked less than a minute ago", labels)
                self.assertEqual(card.rows, before["results"][0]["decorated_rows"])
                self.assertEqual(self.headline(), "1 matching time")
                self.assertEqual(payload, before)

    def test_stale_courses_keep_saved_prefix_and_existing_timestamp_precedence(self):
        self.make_window()
        now = datetime.now(timezone.utc)
        old = (now - timedelta(hours=2, seconds=10)).isoformat()
        recent = (now - timedelta(seconds=30)).isoformat()
        cases = [
            ({"checked_at": old}, "Saved result - Last checked 2 hours ago"),
            ({"stale_since": old}, "Saved result - Last checked 2 hours ago"),
            ({"checked_at": recent, "stale_since": old}, "Saved result - Last checked less than a minute ago"),
            ({"checked_at": "invalid", "stale_since": old}, "Saved result - Check time unavailable"),
        ]
        for fields, expected in cases:
            with self.subTest(fields=fields):
                payload = self.payload()
                payload["generated_at"] = recent
                payload["results"][0].update(stale=True, **fields)
                before = deepcopy(payload)
                self.window.render_snapshot(payload, "Saved on this device")
                card, labels = self.observation_card_texts()
                self.assertIn(expected, labels)
                self.assertEqual(card.rows, before["results"][0]["decorated_rows"])
                self.assertEqual(self.headline(), "1 matching time")
                self.assertEqual(payload, before)

    def test_snapshot_only_times_are_not_described_as_course_checks(self):
        self.make_window()
        now = datetime.now(timezone.utc)
        cases = [
            ((now - timedelta(seconds=30)).isoformat(), "Snapshot updated less than a minute ago"),
            ((now - timedelta(hours=2, seconds=10)).isoformat(), "Snapshot updated 2 hours ago"),
            (None, "Snapshot time unavailable"),
            ("invalid timestamp", "Snapshot time unavailable"),
            ("2033-01-02T10:00:00", "Snapshot time unavailable"),
            ("9999-12-30T10:00:00+00:00", "Snapshot time is in the future"),
        ]
        for generated_at, expected in cases:
            with self.subTest(generated_at=generated_at):
                payload = self.payload()
                payload["generated_at"] = generated_at
                before = deepcopy(payload)
                self.window.render_snapshot(payload, "Shared cache")
                card, labels = self.observation_card_texts()
                self.assertIn(expected, labels)
                self.assertFalse(any(text.startswith("Last checked") for text in labels))
                self.assertEqual(card.rows, before["results"][0]["decorated_rows"])
                self.assertEqual(self.headline(), "1 matching time")
                self.assertEqual(payload, before)

    def test_direct_links_and_unannotated_live_results_make_no_observation_claim(self):
        self.make_window()
        direct = next(row for row in self.window.course_rows
                      if row.site.provider == "direct" and "18" in row.site.holes)
        direct.check.setChecked(True)
        self.window.context = self.window.params()
        payload = self.payload()
        payload["results"].append({
            "site_name": direct.site.name, "direct_booking": True, "hole_label": "18 holes",
            "url": "https://example.invalid/official", "decorated_rows": [], "weather": None,
            "error": None, "checked_at": (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat(),
            "stale": True,
        })
        before = deepcopy(payload)
        self.window.render_snapshot(payload, "Shared cache")
        self.window.show()
        self.app.processEvents()
        links = self.window.results_body.findChildren(ui.DirectCourseCard)
        self.assertEqual(len(links), 1)
        prefixes = ("Last checked", "Snapshot updated", "Check time", "Snapshot time", "Saved result - ")
        self.assertFalse(any(label.text().startswith(prefixes) for label in links[0].findChildren(QLabel)))
        self.assertEqual(payload, before)
        live_results = self.payload()["results"]
        live_before = deepcopy(live_results)
        self.window.render_results(live_results, "Live refresh")
        card, labels = self.observation_card_texts()
        self.assertFalse(any(text.startswith(prefixes) for text in labels))
        self.assertEqual(card.rows, live_before[0]["decorated_rows"])
        self.assertEqual(self.headline(), "1 matching time")
        self.assertEqual(live_results, live_before)

    def test_saved_startup_shows_course_observation_without_rewriting_cached_metadata(self):
        self.make_window()
        now = datetime.now(timezone.utc)
        payload = self.payload()
        payload["generated_at"] = (now - timedelta(seconds=30)).isoformat()
        payload["results"][0].update(checked_at=(now - timedelta(hours=2, seconds=10)).isoformat(), stale=True)
        before = deepcopy(payload)
        path = cache.save_local_snapshot(payload)
        saved_bytes = path.read_bytes()
        self.window.show_initial_cache()
        self.schedule.assert_called_once_with(100)
        card, labels = self.observation_card_texts()
        self.assertIn("Saved result - Last checked 2 hours ago", labels)
        self.assertEqual(card.rows, before["results"][0]["decorated_rows"])
        self.assertEqual(self.headline(), "1 matching time")
        self.assertEqual(self.window.last_results, before["results"])
        self.assertEqual(cache.load_local_snapshot(self.date, "18"), before)
        self.assertEqual(path.read_bytes(), saved_bytes)
        self.assertEqual(payload, before)
