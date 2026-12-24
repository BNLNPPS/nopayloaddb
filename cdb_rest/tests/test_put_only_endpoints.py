from rest_framework.test import APITestCase

from cdb_rest.models import GlobalTag, GlobalTagStatus, PayloadList, PayloadType


class PutOnlyEndpointsTests(APITestCase):
    """The attach and change-status endpoints only implement PUT."""

    urls = [
        '/api/cdb_rest/pl_attach',
        '/api/cdb_rest/payload-lists/attach',
        '/api/cdb_rest/piov_attach',
        '/api/cdb_rest/payload-iovs/attach',
        '/api/cdb_rest/gt_change_status/TestGT/locked',
        '/api/cdb_rest/global-tags/TestGT/change-status/locked',
    ]

    def setUp(self):
        self.unlocked = GlobalTagStatus.objects.create(name='unlocked')
        self.locked = GlobalTagStatus.objects.create(name='locked')
        self.tag = GlobalTag.objects.create(name='TestGT', status=self.unlocked)

    def test_patch_is_not_allowed(self):
        for url in self.urls:
            with self.subTest(url=url):
                response = self.client.patch(url, {}, format='json')

                self.assertEqual(response.status_code, 405)

        self.tag.refresh_from_db()
        self.assertEqual(self.tag.status, self.unlocked)

    def test_allow_header_lists_put_only(self):
        for url in self.urls:
            with self.subTest(url=url):
                response = self.client.options(url)

                self.assertEqual(response.status_code, 200)
                self.assertEqual(response['Allow'], 'PUT, OPTIONS')

    def test_put_still_changes_status(self):
        response = self.client.put('/api/cdb_rest/gt_change_status/TestGT/locked', {}, format='json')

        self.assertEqual(response.status_code, 200)
        self.tag.refresh_from_db()
        self.assertEqual(self.tag.status, self.locked)

    def test_put_still_attaches_payload_list(self):
        payload_type = PayloadType.objects.create(name='TestType')
        payload_list = PayloadList.objects.create(id=1, name='TestType_1', payload_type=payload_type)

        response = self.client.put(
            '/api/cdb_rest/pl_attach',
            {'global_tag': 'TestGT', 'payload_list': 'TestType_1'},
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        payload_list.refresh_from_db()
        self.assertEqual(payload_list.global_tag, self.tag)
