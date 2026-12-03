"""Standalone offline regressions; CacheCourseCoverageTests can be appended unchanged."""
import os
import tempfile
import unittest
from unittest.mock import patch

_runtime = tempfile.TemporaryDirectory(prefix="golfhub-course-coverage-")
_previous_env = {key: os.environ.get(key) for key in ("LOCALAPPDATA", "TEMP", "TMP")}
for _key in _previous_env:
    os.environ[_key] = _runtime.name
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QLabel, QPushButton
from tests.qt_test_support import cleanup_qt_widgets


def tearDownModule():
    cleanup_qt_widgets()
    _runtime.cleanup()
    for key, previous in _previous_env.items():
        if previous is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = previous


class CacheCourseCoverageTests(unittest.TestCase):
    """Absent cached identities remain distinct from checked empty or provider failure."""

    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from pathlib import Path
        from app import shared_cache as cache
        from app import qt_golfhub_app as ui

        self.cache = cache
        self.ui = ui
        self.runtime = self.enterContext(tempfile.TemporaryDirectory(dir=_runtime.name))
        self.enterContext(patch.object(cache, "LOCAL_CACHE_DIR", Path(self.runtime) / "cache"))
        self.callback_errors = []
        for target in ("socket.create_connection", "socket.socket.connect", "socket.socket.connect_ex",
                       "socket.getaddrinfo", "webbrowser.open", "app.qt_golfhub_app.CacheWorker",
                       "app.qt_golfhub_app.ScanWorker", "app.qt_golfhub_app.BookingAssistDialog",
                       "app.qt_golfhub_app.build_booking_assist_plan",
                       "app.qt_golfhub_app.QMessageBox.information", "app.qt_golfhub_app.QMessageBox.warning",
                       "app.qt_golfhub_app.QMessageBox.critical", "app.qt_golfhub_app.QMessageBox.exec"):
            self.enterContext(patch(target, side_effect=AssertionError("Offline coverage fixture")))
        self.enterContext(patch("sys.excepthook", side_effect=lambda *args: self.callback_errors.append(str(args[1]))))
        with patch.object(ui.GolfHub, "show_initial_cache"):
            self.window = ui.GolfHub()
        self.window._stop_deferred_timers()
        self.sites = {site.name: site for site in self.window.sites}
        self.a = self.sites["Araluen"]
        self.b = self.sites["Maylands"]
        self.wembley = self.sites["Wembley"]
        self.direct = next(site for site in self.window.sites
                           if site.provider == "direct" and "18" in site.holes)
        self.dates = ["2030-01-02", "2030-01-04", "2030-01-07"]
        self.context([self.b])

    def tearDown(self):
        self.assertIsNone(self.window.cache_thread)
        self.assertIsNone(self.window.scan_thread)
        cleanup_qt_widgets()
        self.assertEqual(self.callback_errors, [], "Qt callbacks must not raise")

    def context(self, sites, dates=None, players=None, low=None, high=None):
        dates = list(dates or self.dates[:1])
        self.window.context = {"sites": list(sites), "date": dates[0], "dates": dates,
                               "holes": "18", "players": players, "from": low, "to": high}

    def row(self, site=None, date=None, minutes=540, spots=4):
        site, date = site or self.a, date or self.dates[0]
        hour, minute = divmod(minutes, 60)
        return {"time": f"{hour % 12 or 12}:{minute:02d} {'am' if hour < 12 else 'pm'}",
                "minutes": minutes, "spots": spots,
                "source_url": f"https://example.invalid/{site.name}?date={date}&holes=18&time={minutes}"}

    def result(self, site=None, rows=(), date=None, **extra):
        site, date = site or self.a, date or self.dates[0]
        return {"site_name": site.name, "url": f"https://example.invalid/{site.name}?date={date}&holes=18",
                "hole_label": "18 holes", "decorated_rows": list(rows), "weather": None,
                "error": None, **extra}

    def payload(self, *results, date=None):
        from datetime import datetime, timezone
        return {"schema": 1, "date": date or self.dates[0], "holes": "18",
                "generated_at": datetime.now(timezone.utc).isoformat(), "results": list(results)}

    @staticmethod
    def texts(widget):
        return [label.text() for label in widget.findChildren(QLabel)]

    def notes(self, widget=None):
        return [label for label in (widget or self.window.results_body).findChildren(QLabel)
                if label.text().startswith("Cached availability is missing")]

    def summary(self):
        return self.window.results_layout.itemAt(0).widget()

    def headline(self):
        return self.summary().findChild(QLabel, "SummaryValue").text()

    def render_single(self, payload):
        from copy import deepcopy
        original = deepcopy(payload)
        path = self.cache.save_local_snapshot(payload)
        before = path.read_bytes()
        self.window.render_snapshot(payload, "Shared cache")
        self.assertEqual(payload, original)
        self.assertEqual(path.read_bytes(), before)

    def render_days(self, snapshots):
        from copy import deepcopy
        original = deepcopy(snapshots)
        saved = {self.cache.save_local_snapshot(payload): None for payload in snapshots.values()}
        saved = {path: path.read_bytes() for path in saved}
        self.window.render_snapshot_batch(snapshots, {date: "Shared cache" for date in snapshots})
        self.assertEqual(snapshots, original)
        for path, before in saved.items():
            self.assertEqual(path.read_bytes(), before)

    def single_note(self, names=None):
        names = (self.b.name,) if names is None else names
        count = len(names)
        return (f"Cached availability is missing for {count} selected {'course' if count == 1 else 'courses'}: "
                + ", ".join(names) + ". Try Find Tee Times again or use Refresh Live.")

    def day_note(self, names=None):
        names = (self.b.name,) if names is None else names
        count = len(names)
        return (f"Cached availability is missing for {count} selected {'course' if count == 1 else 'courses'}: "
                + ", ".join(names) + ". Try Find Tee Times again, or select this date alone and use Refresh Live.")

    def summary_note(self, days=1):
        return (f"Cached availability is missing for some selected courses on {days} {'day' if days == 1 else 'days'}"
                ". Open the date sections for details.")

    def test_single_absent_course_is_incomplete_without_zero_or_filter_relaxation_advice(self):
        self.render_single(self.payload(self.result()))
        self.assertEqual(self.headline(), "Availability incomplete")
        self.assertEqual(self.window.status.text(), "Cached availability is missing for 1 selected course")
        self.assertEqual([note.text() for note in self.notes()], [self.single_note()])
        texts = self.texts(self.window.results_body)
        self.assertFalse(any("0 matching" in text or "Try Any time" in text
                             or "No results were returned" in text for text in texts))
        self.assertEqual(self.window.last_results, [])
        self.assertEqual(self.window.results_body.findChildren(self.ui.TeeTimeCard), [])
        self.assertEqual(self.summary().findChildren(QLabel, "Warning"), [])
        self.assertTrue(self.window.header_status.text().startswith("SHARED CACHE /"))

    def test_single_explicit_empty_and_filter_excluded_observations_keep_no_match_behavior(self):
        self.context([self.b], players=4, low=540, high=600)
        for rows in ([], [self.row(self.b, minutes=539), self.row(self.b, minutes=550, spots=3),
                          self.row(self.b, minutes=601)]):
            with self.subTest(rows=rows):
                result = self.result(self.b, rows)
                self.render_single(self.payload(result))
                self.assertEqual(self.headline(), "0 matching times")
                self.assertEqual(self.window.status.text(), "0 matching tee times across 0 courses")
                self.assertEqual(self.notes(), [])
                self.assertTrue(any("No live tee times matched these filters" in text
                                    for text in self.texts(self.window.results_body)))
                self.assertEqual(self.window.last_results, [result])

    def test_single_positive_partial_cache_keeps_counts_age_raw_rows_and_dated_book_context(self):
        from datetime import datetime, timedelta, timezone
        self.context([self.a, self.b], players=4, low=480, high=600)
        submitted = dict(self.window.context)
        result = self.result(rows=[self.row()], checked_at=(datetime.now(timezone.utc) - timedelta(hours=2)).isoformat())
        with patch.object(self.window, "open_tee_time") as handoff:
            self.render_single(self.payload(result))
            self.assertEqual(self.headline(), "1 matching time")
            self.assertEqual(self.window.status.text(), "1 matching tee time across 1 course")
            self.assertEqual([note.text() for note in self.notes()], [self.single_note()])
            card = self.window.results_body.findChild(self.ui.ResultCard)
            self.assertIn("Last checked 2 hours ago", self.texts(card))
            self.window.context = dict(submitted, date="2030-01-10", dates=["2030-01-10"], holes="9", players=1)
            next(button for button in card.findChildren(QPushButton) if button.text() == "BOOK").click()
        handoff.assert_called_once_with(result, result["decorated_rows"][0], context=submitted)
        self.assertIn(f"date={self.dates[0]}&holes=18", handoff.call_args.args[1]["source_url"])
        self.assertEqual(self.window.last_results, [result])

    def test_single_calendar_availability_keeps_headline_with_separate_missing_coverage_note(self):
        self.context([self.wembley, self.b])
        result = self.result(self.wembley, calendar_availability="available")
        self.render_single(self.payload(result))
        self.assertEqual(self.headline(), "Wembley bookings available")
        self.assertEqual(self.window.status.text(), "Wembley has booking availability - open it to view exact times")
        self.assertEqual([note.text() for note in self.notes()], [self.single_note()])
        self.assertEqual(self.window.last_results, [result])

    def test_single_provider_error_and_absent_course_keep_distinct_warnings(self):
        self.context([self.a, self.b])
        result = self.result(error="Synthetic provider failure")
        self.render_single(self.payload(result))
        self.assertEqual(self.headline(), "Availability incomplete")
        self.assertEqual(self.window.status.text(), "Availability could not be checked for 1 course")
        self.assertEqual([note.text() for note in self.summary().findChildren(QLabel, "Warning")], [
            "Availability could not be checked for 1 course. Open the course cards for details."])
        self.assertEqual([note.text() for note in self.notes()], [self.single_note()])
        self.assertEqual(self.window.last_results, [result])
        self.assertEqual(len(self.window.results_body.findChildren(self.ui.ResultCard)), 1)

    def test_direct_only_and_complete_mixed_cache_do_not_gain_missing_integrated_coverage(self):
        for include_integrated in (False, True):
            with self.subTest(include_integrated=include_integrated):
                self.context([self.a, self.direct] if include_integrated else [self.direct])
                self.render_single(self.payload(*([self.result()] if include_integrated else [])))
                self.assertEqual(self.notes(), [])
                links = self.window.results_body.findChildren(self.ui.DirectCourseCard)
                self.assertEqual([card.result["site_name"] for card in links], [self.direct.name])
                self.assertEqual(self.headline(), "0 matching times")

    def test_batch_missing_course_missing_date_and_observed_empty_are_distinct(self):
        self.context([self.b], self.dates)
        self.render_days({self.dates[0]: self.payload(self.result()),
                          self.dates[2]: self.payload(self.result(self.b, date=self.dates[2]), date=self.dates[2])})
        self.assertEqual(self.headline(), "Availability incomplete across 2 loaded days")
        self.assertEqual(self.window.status.text(), "Availability incomplete across 2 loaded days")
        self.assertEqual(self.window.header_status.text(), "SHARED CACHE / 2 OF 3 DAYS")
        self.assertEqual([note.text() for note in self.notes(self.summary())], [self.summary_note()])
        absent, missing_date, empty = self.window.day_sections
        self.assertIn("Availability incomplete - 1 course missing from cache", absent.toggle.text())
        self.assertIn("Availability not checked", missing_date.toggle.text())
        self.assertIn("No matching live times", empty.toggle.text())
        for section in self.window.day_sections:
            section.set_expanded(True)
        self.assertEqual([note.text() for note in self.notes(absent.body)], [self.day_note()])
        self.assertNotIn("No live tee times matched these filters on this day.", self.texts(absent.body))
        self.assertEqual(self.notes(missing_date.body), [])
        self.assertTrue(any("Availability could not be checked for this date" in text for text in self.texts(missing_date.body)))
        self.assertEqual(self.notes(empty.body), [])
        self.assertIn("No live tee times matched these filters on this day.", self.texts(empty.body))

    def test_batch_positive_partial_day_keeps_totals_and_qualifies_day_detail(self):
        self.context([self.a, self.b], self.dates[:2])
        self.render_days({self.dates[0]: self.payload(self.result(rows=[self.row()])),
                          self.dates[1]: self.payload(self.result(date=self.dates[1]),
                                                     self.result(self.b, date=self.dates[1]), date=self.dates[1])})
        self.assertEqual(self.headline(), "1 matching time across 2 days")
        self.assertEqual(self.window.status.text(), "1 matching tee time across 2 days")
        self.assertEqual([note.text() for note in self.notes(self.summary())], [self.summary_note()])
        self.assertIn("1 time across 1 course - 1 course missing from cache", self.window.day_sections[0].toggle.text())
        self.assertIn("No matching live times", self.window.day_sections[1].toggle.text())
        self.assertEqual(len(self.window.results_body.findChildren(self.ui.TeeTimeCard)), 1)

    def test_batch_provider_errors_keep_existing_warning_and_add_independent_coverage(self):
        self.context([self.a, self.b], self.dates[:2])
        self.render_days({self.dates[0]: self.payload(self.result(error="Synthetic provider failure")),
                          self.dates[1]: self.payload(self.result(date=self.dates[1]),
                                                     self.result(self.b, date=self.dates[1]), date=self.dates[1])})
        self.assertEqual(self.headline(), "Availability incomplete across 2 days")
        self.assertEqual([note.text() for note in self.summary().findChildren(QLabel, "Warning")], [
            "Availability could not be checked for some courses on 1 day. Open the date sections for details."])
        self.assertEqual([note.text() for note in self.notes(self.summary())], [self.summary_note()])
        first = self.window.day_sections[0]
        self.assertIn("Availability incomplete - 1 course unavailable - 1 course missing from cache", first.toggle.text())
        self.assertEqual([note.text() for note in self.notes(first.body)], [self.day_note()])
        self.assertEqual(len(first.body.findChildren(self.ui.ResultCard)), 1)

    def test_lazy_partial_day_keeps_coverage_and_original_submitted_booking_context(self):
        self.context([self.a, self.b], self.dates[:2], players=4, low=480, high=600)
        submitted = dict(self.window.context)
        second = self.result(rows=[self.row(date=self.dates[1]), self.row(date=self.dates[1], spots=1)], date=self.dates[1])
        with patch.object(self.window, "open_tee_time") as handoff:
            self.render_days({self.dates[0]: self.payload(self.result(rows=[self.row()]), self.result(self.b)),
                              self.dates[1]: self.payload(second, date=self.dates[1])})
            lazy = self.window.day_sections[1]
            self.assertFalse(lazy._built)
            self.window.context = dict(submitted, sites=[self.direct], date="2030-01-10", dates=["2030-01-10"],
                                       holes="9", players=1, **{"from": 720, "to": 1080})
            self.window.set_all(False)
            self.window.players.setCurrentText("1")
            self.window.time_preset.setCurrentText("Afternoon")
            lazy.set_expanded(True)
            self.assertEqual([note.text() for note in self.notes(lazy.body)], [self.day_note()])
            self.assertIn("1 time across 1 course - 1 course missing from cache", lazy.toggle.text())
            cards = lazy.body.findChildren(self.ui.ResultCard)
            self.assertEqual(len(cards), 1)
            self.assertEqual(cards[0].date_str, self.dates[1])
            books = [button for button in lazy.body.findChildren(QPushButton) if button.text() == "BOOK"]
            self.assertEqual(len(books), 1)
            books[0].click()
        handoff.assert_called_once_with(second, second["decorated_rows"][0], context=submitted)
        self.assertIn(f"date={self.dates[1]}&holes=18", handoff.call_args.args[1]["source_url"])

    def test_coverage_uses_submitted_sites_despite_pending_controls_and_ignores_unselected_rows(self):
        self.context([self.a, self.b])
        self.window.set_all(False)
        self.window.players.setCurrentText("1")
        self.window.time_preset.setCurrentText("Afternoon")
        next(row for row in self.window.course_rows if row.site.name == self.direct.name).check.setChecked(True)
        payload = self.payload(self.result(), self.result(self.wembley, error="Unselected error"))
        self.render_single(payload)
        self.assertEqual([note.text() for note in self.notes()], [self.single_note()])
        self.assertEqual(self.headline(), "Availability incomplete")
        self.assertEqual(self.window.last_results, [payload["results"][0]])
        self.assertEqual(self.summary().findChildren(QLabel, "Warning"), [])

    def test_direct_render_callers_keep_existing_no_coverage_metadata_contract(self):
        self.context([self.a, self.b])
        self.window.render_results([self.result()], "Direct source caller")
        self.assertEqual(self.headline(), "0 matching times")
        self.assertEqual(self.notes(), [])
        self.context([self.a, self.b], self.dates[:2])
        self.window.render_multi_results([
            {"date": date, "results": [self.result(date=date)], "source": "Direct source caller"}
            for date in self.dates[:2]], "2 of 2 dates loaded")
        self.assertEqual(self.headline(), "0 matching times across 2 days")
        self.assertEqual(self.notes(), [])
        for section in self.window.day_sections:
            section.set_expanded(True)
            self.assertIn("No matching live times", section.toggle.text())
            self.assertIn("No live tee times matched these filters on this day.", self.texts(section.body))

    def test_coverage_and_provider_notes_wrap_at_compact_width(self):
        selected = [site for site in self.window.sites if site.provider != "direct" and "18" in site.holes]
        self.context(selected)
        self.render_single(self.payload(self.result(error="Synthetic provider failure")))
        self.window.resize(980, 640)
        self.window.show()
        self.app.processEvents()
        notes = self.notes(self.summary())
        self.assertEqual([note.text() for note in notes], [self.single_note(tuple(sorted(site.name for site in selected if site.name != self.a.name)))])
        self.assertEqual(len(self.summary().findChildren(QLabel, "Warning")), 1)
        note = notes[0]
        self.window.results_scroll.ensureWidgetVisible(note)
        self.app.processEvents()
        self.assertTrue(note.isVisible())
        self.assertTrue(note.wordWrap())
        self.assertGreater(note.width(), 0)
        self.assertGreaterEqual(note.height(), note.heightForWidth(note.width()))
        self.assertLessEqual(note.geometry().right(), self.summary().width())


if __name__ == "__main__":
    unittest.main()
