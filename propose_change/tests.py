from django.test import TestCase

from map.models import Location
from .models import ChangeProposal


class ChangeProposalTests(TestCase):
    def test_invalid_proposal_preserves_the_selected_location(self):
        location = Location.objects.create(title='Jugendtreff', latitude=51.5,
                                           longitude=9.9, is_on_placem=False)
        url = f'/propose_change/?id={location.pk}'
        self.assertContains(self.client.get(url), location.title)

        data = {'location_to_change': location.pk, 'change_proposal': ''}
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, response.context['form'].errors['change_proposal'][0])
        self.assertContains(response, location.title)
        self.assertFalse(ChangeProposal.objects.exists())

        data['change_proposal'] = 'Neue Öffnungszeiten'
        response = self.client.post(url, data)
        self.assertRedirects(response, '/map', fetch_redirect_response=False)
        self.assertEqual(ChangeProposal.objects.get().location_to_change, location)

    def test_missing_location_can_be_reselected(self):
        response = self.client.post('/propose_change/?id=999',
                                    {'location_to_change': '999', 'change_proposal': 'Neue Adresse'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, response.context['form'].errors['location_to_change'][0])
        self.assertContains(response, 'Neue Adresse')
        self.assertContains(response, '<select')
