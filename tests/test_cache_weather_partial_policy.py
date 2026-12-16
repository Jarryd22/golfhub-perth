import copy
import unittest
from datetime import date, timedelta
from unittest.mock import patch
from app import golfhub_core as core
from scripts.weather_state import WeatherRequestPolicy, DAILY_FIELDS


class PartialPolicyTests(unittest.TestCase):
    def setUp(self):
        core.preload_weather_cache({})
        self.days = [(date(2026, 12, 16) + timedelta(days=i)).isoformat() for i in range(16)]
        self.daily = {'time': self.days}
        for key, value in zip(DAILY_FIELDS, (0, 20, 10, 0, 0, 5)):
            self.daily[key] = [value] * 16
            self.daily[key][1] = 0

    def tearDown(self):
        core.preload_weather_cache({})

    def test_partial_policy_keeps_good_days_and_true_zero_without_mutating_response(self):
        for key in DAILY_FIELDS:
            with self.subTest(field=key):
                core.preload_weather_cache({})
                response = {'daily': copy.deepcopy(self.daily)}
                response['daily'][key][-1] = None
                original = copy.deepcopy(response)
                with patch.object(core, 'fetch_json', return_value=response) as fetch, \
                     patch.object(core, 'geocode_location', return_value=(-31.9, 115.9)):
                    policy = WeatherRequestPolicy()
                    valid = core.get_weather_for_date('fixture', self.days[0], 'Course', retry_budget=policy)
                    zero = core.get_weather_for_date('fixture', self.days[1], 'Course', retry_budget=policy)
                    missing = core.get_weather_for_date('fixture', self.days[-1], 'Course', retry_budget=policy)
                    self.assertEqual(valid['tmax'], 20)
                    self.assertEqual((zero['tmax'], zero['tmin'], zero['wind']), (0, 0, 0))
                    self.assertIsNone(missing)
                    self.assertEqual(set(core.weather_cache_snapshot()['fixture']), set(self.days[:-1]))
                    fetch.assert_called_once()
                self.assertEqual(response, original)

    def test_all_incomplete_remains_rejected(self):
        self.daily['temperature_2m_min'] = [None] * 16
        with patch.object(core, 'fetch_json', return_value={'daily': self.daily}):
            with self.assertRaises(ValueError):
                WeatherRequestPolicy().fetch_json('https://fixture.invalid')

    def test_malformed_array_shape_remains_rejected(self):
        self.daily['temperature_2m_min'] = [10] * 15
        with patch.object(core, 'fetch_json', return_value={'daily': self.daily}):
            with self.assertRaises(ValueError):
                WeatherRequestPolicy().fetch_json('https://fixture.invalid')
