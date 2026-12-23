import unittest
from types import SimpleNamespace

from cdb_rest.iov_comparisons import get_iov_config


class IOVEndConflictTests(unittest.TestCase):
    def test_end_before_next_start_does_not_conflict(self):
        iov = SimpleNamespace(major_iov_end=5, minor_iov_end=2)
        for mode in ('discrete', 'continuous'):
            with self.subTest(mode=mode):
                check = get_iov_config(mode)['is_conflicting_iov_end']
                self.assertFalse(check(iov, 5, 3))
                self.assertFalse(check(iov, 6, 0))

    def test_equal_boundary_depends_on_mode(self):
        iov = SimpleNamespace(major_iov_end=5, minor_iov_end=2)
        self.assertTrue(get_iov_config('discrete')['is_conflicting_iov_end'](iov, 5, 2))
        self.assertFalse(get_iov_config('continuous')['is_conflicting_iov_end'](iov, 5, 2))

    def test_end_after_next_start_conflicts(self):
        iov = SimpleNamespace(major_iov_end=5, minor_iov_end=3)
        for mode in ('discrete', 'continuous'):
            with self.subTest(mode=mode):
                check = get_iov_config(mode)['is_conflicting_iov_end']
                self.assertTrue(check(iov, 5, 2))
                self.assertTrue(check(iov, 4, 999))
