"""Exercise the physical alignment and endpoint decoding without field files."""
from datetime import datetime
import unittest

from shared_clock import check_alignment, endpoints


class TestPairing(unittest.TestCase):
    def test_offsets_and_equal_size_misalignment(self):
        local = datetime.fromisoformat("2020-11-01T01:00:00-07:00")
        utc = datetime.fromisoformat("2020-11-01T08:00:00+00:00")
        repeated = datetime.fromisoformat("2020-11-01T01:00:00-08:00")
        check_alignment({local: 1}, {utc: 2})
        with self.assertRaisesRegex(ValueError, "Different missing hours"):
            check_alignment({local: 1}, {repeated: 2})

    def test_gain_endpoints_follow_a(self):
        row = dict(min_gain="-1", max_gain="2", min_state="10", max_state="00")
        self.assertEqual(endpoints(row), (2, -1))
        self.assertEqual(endpoints(dict(row, min_state="01", max_state="11")), (-1, 2))
        self.assertEqual(endpoints(dict(row, min_gain="0", max_gain="0", min_state="00")), (0, 0))


if __name__ == "__main__":
    unittest.main()
