from django.test import TestCase

from map.models import Location


class SuggestionTests(TestCase):
    def test_coordinates_from_map_are_preserved(self):
        response = self.client.get('/suggestion/?lat=51.5&lng=9.9')
        self.assertContains(response, 'type="hidden" name="latitude" value="51.5"')
        self.assertContains(response, 'type="hidden" name="longitude" value="9.9"')

    def test_invalid_suggestion_can_be_corrected(self):
        url = '/suggestion/?lat=51.5&lng=9.9'
        data = {'title': 'Jugendtreff', 'latitude': '51.5', 'longitude': '9.9',
                'tags': 'treff', 'homepage': 'invalid url'}
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, 200)
        form = response.context['form']
        self.assertContains(response, form.errors['homepage'][0])
        self.assertContains(response, 'value="Jugendtreff"')
        self.assertFalse(Location.objects.exists())

        data['homepage'] = 'https://example.org/'
        response = self.client.post(url, data)
        self.assertRedirects(response, '/map', fetch_redirect_response=False)
        self.assertEqual(Location.objects.get().title, data['title'])

    def test_invalid_hidden_coordinate_is_editable(self):
        response = self.client.post('/suggestion/?lat=bad&lng=9.9',
                                    {'latitude': 'bad', 'longitude': '9.9'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, response.context['form'].errors['latitude'][0])
        self.assertNotContains(response, 'type="hidden" name="latitude"')
