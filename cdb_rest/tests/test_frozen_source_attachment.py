from rest_framework.test import APITestCase

from cdb_rest.models import GlobalTag, GlobalTagStatus, PayloadIOV, PayloadList, PayloadType


class FrozenSourceAttachmentTests(APITestCase):
    def setUp(self):
        frozen = GlobalTagStatus.objects.create(name='frozen')
        unlocked = GlobalTagStatus.objects.create(name='unlocked')
        self.frozen_tag = GlobalTag.objects.create(name='FrozenTag', status=frozen)
        self.mutable_tag = GlobalTag.objects.create(name='MutableTag', status=unlocked)
        payload_type = PayloadType.objects.create(name='Type')
        self.source_list = PayloadList.objects.create(
            id=1, name='Type_1', global_tag=self.frozen_tag, payload_type=payload_type,
        )
        self.target_list = PayloadList.objects.create(
            id=2, name='Type_2', global_tag=self.mutable_tag, payload_type=payload_type,
        )

    def test_payload_list_cannot_move_out_of_frozen_tag(self):
        response = self.client.put('/api/cdb_rest/pl_attach', {
            'global_tag': 'MutableTag', 'payload_list': self.source_list.name,
        }, format='json')

        self.assertEqual(response.status_code, 409)
        self.source_list.refresh_from_db()
        self.assertEqual(self.source_list.global_tag, self.frozen_tag)

    def test_payload_iov_cannot_move_out_of_frozen_tag(self):
        iov = PayloadIOV.objects.create(
            payload_url='payload.dat', checksum='checksum',
            major_iov=1, minor_iov=0, major_iov_end=2, minor_iov_end=0,
            comb_iov=1, payload_list=self.source_list,
        )

        response = self.client.put('/api/cdb_rest/piov_attach', {
            'payload_list': self.target_list.name, 'piov_id': iov.id,
        }, format='json')

        self.assertEqual(response.status_code, 409)
        iov.refresh_from_db()
        self.assertEqual(iov.payload_list, self.source_list)
