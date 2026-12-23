import unittest
from decimal import Decimal, getcontext

from cdb_rest.iov_comparisons import compute_comb_iov


class CombinedIOVTests(unittest.TestCase):
    def test_large_major_retains_minor_precision(self):
        self.assertEqual(
            compute_comb_iov(10**9, 12345),
            Decimal('1000000000.0000000000000012345'),
        )
        self.assertEqual(
            compute_comb_iov(10**15, 1),
            Decimal('1000000000000000.0000000000000000001'),
        )

    def test_full_bigint_values_fit_without_rounding(self):
        maximum = 2**63 - 1
        self.assertEqual(
            compute_comb_iov(maximum, maximum),
            Decimal('9223372036854775807.9223372036854775807'),
        )

    def test_decimal_context_is_restored(self):
        previous_precision = getcontext().prec
        compute_comb_iov(10**15, 1)
        self.assertEqual(getcontext().prec, previous_precision)
