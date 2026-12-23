from rest_framework.test import APITestCase

from cdb_rest.models import GlobalTag, GlobalTagStatus


class FrozenStatusTests(APITestCase):
    def setUp(self):
        self.unlocked = GlobalTagStatus.objects.create(name='unlocked')
        self.locked = GlobalTagStatus.objects.create(name='locked')
        self.frozen = GlobalTagStatus.objects.create(name='frozen')

    def test_frozen_tag_cannot_be_unlocked(self):
        tag = GlobalTag.objects.create(name='FrozenTag', status=self.frozen)

        response = self.client.put('/api/cdb_rest/gt_change_status/FrozenTag/unlocked', {}, format='json')

        self.assertEqual(response.status_code, 409)
        tag.refresh_from_db()
        self.assertEqual(tag.status, self.frozen)

    def test_unlocked_tag_can_still_be_locked(self):
        tag = GlobalTag.objects.create(name='UnlockedTag', status=self.unlocked)

        response = self.client.put('/api/cdb_rest/gt_change_status/UnlockedTag/locked', {}, format='json')

        self.assertEqual(response.status_code, 200)
        tag.refresh_from_db()
        self.assertEqual(tag.status, self.locked)
