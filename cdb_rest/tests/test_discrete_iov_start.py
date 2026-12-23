import unittest
from types import SimpleNamespace

from cdb_rest.iov_comparisons import is_conflicting_iov_discrete


class DiscreteIOVStartConflictTests(unittest.TestCase):
    def test_start_after_end_within_same_major_is_allowed(self):
        new_iov = SimpleNamespace(major_iov=5, minor_iov=9)
        self.assertFalse(is_conflicting_iov_discrete(new_iov, 5, 3))

    def test_equal_or_earlier_start_conflicts(self):
        for start in ((5, 3), (5, 2), (4, 99)):
            with self.subTest(start=start):
                new_iov = SimpleNamespace(major_iov=start[0], minor_iov=start[1])
                self.assertTrue(is_conflicting_iov_discrete(new_iov, 5, 3))

    def test_later_major_is_allowed(self):
        new_iov = SimpleNamespace(major_iov=6, minor_iov=0)
        self.assertFalse(is_conflicting_iov_discrete(new_iov, 5, 99))
