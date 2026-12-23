import unittest
from types import SimpleNamespace

from cdb_rest.iov_comparisons import get_iov_config


class LockedTagTailConflictTests(unittest.TestCase):
    def test_new_iov_start_before_previous_end_conflicts_in_both_modes(self):
        new_iov = SimpleNamespace(major_iov=10, minor_iov=2)
        for mode in ('discrete', 'continuous'):
            with self.subTest(mode=mode):
                check = get_iov_config(mode)['is_conflicting_iov_tail']
                self.assertTrue(check(new_iov, 10, 3))

    def test_equal_boundary_depends_on_mode(self):
        new_iov = SimpleNamespace(major_iov=10, minor_iov=2)
        self.assertTrue(get_iov_config('discrete')['is_conflicting_iov_tail'](new_iov, 10, 2))
        self.assertFalse(get_iov_config('continuous')['is_conflicting_iov_tail'](new_iov, 10, 2))

    def test_new_iov_start_after_previous_end_is_allowed(self):
        new_iov = SimpleNamespace(major_iov=10, minor_iov=4)
        for mode in ('discrete', 'continuous'):
            with self.subTest(mode=mode):
                check = get_iov_config(mode)['is_conflicting_iov_tail']
                self.assertFalse(check(new_iov, 10, 3))
                self.assertFalse(check(new_iov, 9, 999))
