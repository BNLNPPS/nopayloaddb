import unittest

from nopayloaddb.middleware import RequestMiddleware, get_current_request


class RequestMiddlewareTests(unittest.TestCase):
    def test_request_is_available_during_processing_and_cleared_afterward(self):
        request = object()

        def respond(current):
            self.assertIs(get_current_request(), current)
            return 'ok'

        self.assertEqual(RequestMiddleware(respond)(request), 'ok')
        self.assertIsNone(get_current_request())

    def test_request_is_cleared_when_processing_raises(self):
        request = object()

        def fail(current):
            self.assertIs(get_current_request(), current)
            raise RuntimeError('boom')

        with self.assertRaises(RuntimeError):
            RequestMiddleware(fail)(request)
        self.assertIsNone(get_current_request())
