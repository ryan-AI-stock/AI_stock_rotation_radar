import unittest
from unittest.mock import patch

from r1.official_readiness import run_with_retries


class OfficialReadinessTest(unittest.TestCase):
    @patch("r1.official_readiness.time.sleep")
    @patch("r1.official_readiness.subprocess.run")
    def test_pending_can_recover(self, run, sleep):
        run.side_effect = [type("Result", (), {"returncode": code})() for code in (75, 0)]
        self.assertEqual(run_with_retries(["command"]), 0)
        self.assertEqual(run.call_count, 2)
        sleep.assert_called_once()

    @patch("r1.official_readiness.time.sleep")
    @patch("r1.official_readiness.subprocess.run")
    def test_errors_are_not_treated_as_pending(self, run, sleep):
        run.return_value.returncode = 1
        self.assertEqual(run_with_retries(["command"]), 1)
        run.assert_called_once()
        sleep.assert_not_called()

    @patch("r1.official_readiness.time.sleep")
    @patch("r1.official_readiness.subprocess.run")
    def test_pending_is_bounded(self, run, sleep):
        run.return_value.returncode = 75
        self.assertEqual(run_with_retries(["command"]), 75)
        self.assertEqual(run.call_count, 3)
        self.assertEqual(sleep.call_count, 2)
