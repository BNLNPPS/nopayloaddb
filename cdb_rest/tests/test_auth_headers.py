import unittest

from cdb_rest.auth_headers import parse_bearer_token


class BearerHeaderTests(unittest.TestCase):
    def test_accepts_token(self):
        self.assertEqual(parse_bearer_token('Bearer token'), 'token')
        self.assertEqual(parse_bearer_token('Bearer   token'), 'token')

    def test_rejects_missing_or_extra_components(self):
        for header in ('', 'Bearer', 'Bearer token extra', 'Basic token'):
            with self.subTest(header=header):
                with self.assertRaises(ValueError):
                    parse_bearer_token(header)
