import os
from unittest import TestCase
from unittest.mock import patch

from django.core.exceptions import ImproperlyConfigured

from config.env import (
    allowed_hosts,
    env_bool,
    env_float,
    env_int,
    env_list,
    required_env,
)


class EnvironmentParserTests(TestCase):
    def test_required_env_rejects_missing_or_blank_value(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ImproperlyConfigured):
                required_env("DJANGO_SECRET_KEY")

        with patch.dict(os.environ, {"DJANGO_SECRET_KEY": "   "}, clear=True):
            with self.assertRaises(ImproperlyConfigured):
                required_env("DJANGO_SECRET_KEY")

    def test_env_bool_accepts_explicit_values_and_rejects_unknown_value(self):
        for raw, expected in (
            ("true", True),
            ("1", True),
            ("yes", True),
            ("on", True),
            ("false", False),
            ("0", False),
            ("NO", False),
            ("off", False),
        ):
            with self.subTest(raw=raw), patch.dict(
                os.environ, {"FLAG": raw}, clear=True
            ):
                self.assertIs(env_bool("FLAG"), expected)

        with patch.dict(os.environ, {"FLAG": "maybe"}, clear=True):
            with self.assertRaises(ImproperlyConfigured):
                env_bool("FLAG")

    def test_env_bool_uses_false_default_when_missing(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(env_bool("DJANGO_DEBUG"))

    def test_env_list_trims_values_and_drops_empty_items(self):
        with patch.dict(
            os.environ,
            {"HOSTS": " example.com, api.example.com, ,"},
            clear=True,
        ):
            self.assertEqual(
                env_list("HOSTS"),
                ["example.com", "api.example.com"],
            )

    def test_numeric_parsers_accept_valid_values(self):
        with patch.dict(
            os.environ,
            {"COUNT": "12", "TIMEOUT": "2.5"},
            clear=True,
        ):
            self.assertEqual(env_int("COUNT", 30, minimum=1), 12)
            self.assertEqual(env_float("TIMEOUT", 20.0, minimum=0.1), 2.5)

    def test_numeric_parsers_reject_invalid_or_below_minimum_values(self):
        with patch.dict(
            os.environ,
            {"COUNT": "0", "TIMEOUT": "invalid"},
            clear=True,
        ):
            with self.assertRaises(ImproperlyConfigured):
                env_int("COUNT", 30, minimum=1)
            with self.assertRaises(ImproperlyConfigured):
                env_float("TIMEOUT", 20.0, minimum=0.1)

    def test_allowed_hosts_requires_a_host_in_production(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(allowed_hosts(debug=True), [])
            with self.assertRaises(ImproperlyConfigured):
                allowed_hosts(debug=False)

    def test_allowed_hosts_returns_configured_production_hosts(self):
        with patch.dict(
            os.environ,
            {"DJANGO_ALLOWED_HOSTS": "example.com, api.example.com"},
            clear=True,
        ):
            self.assertEqual(
                allowed_hosts(debug=False),
                ["example.com", "api.example.com"],
            )
