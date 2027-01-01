from unittest.mock import patch

from django.test import SimpleTestCase
from rest_framework.test import APIClient


class PayloadIOVQueryTests(SimpleTestCase):
    endpoints = (
        "/api/cdb_rest/payloadiovs/",
        "/api/cdb_rest/payload-iovs/query/",
    )

    def setUp(self):
        self.client = APIClient()
        self.params = {
            "gtName": "test",
            "majorIOV": "1",
            "minorIOV": "0",
        }

    def test_invalid_parameters(self):
        cases = [{}]

        for field in self.params:
            params = self.params.copy()
            del params[field]
            cases.append(params)

            for value in ("", " "):
                cases.append(dict(self.params, **{field: value}))

        for field in ("majorIOV", "minorIOV"):
            for value in (
                "abc", "1.5", "NaN", "Infinity", "1e3",
                str(2**63), str(-(2**63) - 1),
            ):
                cases.append(dict(self.params, **{field: value}))

        for endpoint in self.endpoints:
            for params in cases:
                with self.subTest(endpoint=endpoint, params=params):
                    with patch("cdb_rest.views.connections") as connections:
                        cursor = connections.__getitem__.return_value
                        cursor = cursor.cursor.return_value.__enter__.return_value
                        cursor.fetchall.return_value = []

                        response = self.client.get(endpoint, params)

                        self.assertEqual(response.status_code, 400)
                        expected_fields = {
                            field for field, value in self.params.items()
                            if params.get(field) != value
                        }
                        self.assertEqual(set(response.json()), expected_fields)
                        connections.__getitem__.assert_not_called()

    def test_unknown_global_tag(self):
        for endpoint in self.endpoints:
            with self.subTest(endpoint=endpoint):
                with patch("cdb_rest.views.connections") as connections:
                    cursor = connections.__getitem__.return_value
                    cursor = cursor.cursor.return_value.__enter__.return_value
                    cursor.fetchall.return_value = []

                    response = self.client.get(endpoint, self.params)

                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.json(), [])
                    cursor.execute.assert_called_once()

    def test_response_formats(self):
        columns = (
            "payload_type_name", "payload_url", "checksum",
            "size", "major_iov", "minor_iov",
            "major_iov_end", "minor_iov_end", "revision",
        )
        row = ("Alignment", "test.root", "abc", 100, 1, 0, 2, 0, 1)

        for endpoint in self.endpoints:
            for shape in (None, "dict"):
                with self.subTest(endpoint=endpoint, shape=shape):
                    with patch("cdb_rest.views.connections") as connections, \
                         patch("cdb_rest.views.random.choice", return_value="read_db_1"):
                        cursor = connections.__getitem__.return_value.cursor.return_value
                        cursor = cursor.__enter__.return_value
                        cursor.description = [(name,) for name in columns]
                        cursor.fetchall.return_value = [row]

                        params = self.params.copy()
                        if shape:
                            params["shape"] = shape

                        response = self.client.get(endpoint, params)
                        expected = [dict(zip(columns, row))] if shape else [list(row)]

                        self.assertEqual(response.status_code, 200)
                        self.assertEqual(response.json(), expected)
                        connections.__getitem__.assert_called_once_with("read_db_1")
                        cursor.execute.assert_called_once()
