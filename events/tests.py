"""Automatic checks of the project requirements. Run with: python manage.py test"""
import shutil
import tempfile
from datetime import timedelta
from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from .models import Event

# The tests must not write inside the real media directory.
TEST_MEDIA = tempfile.mkdtemp()


def make_image(name='poster.png'):
    """Return a small valid image, as if it had been chosen in the form."""
    buffer = BytesIO()
    Image.new('RGB', (20, 30), 'blue').save(buffer, 'PNG')
    return SimpleUploadedFile(name, buffer.getvalue(), content_type='image/png')


@override_settings(MEDIA_ROOT=TEST_MEDIA)
class EventTests(TestCase):

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEST_MEDIA, ignore_errors=True)

    def setUp(self):
        self.today = timezone.localdate()
        self.past = self.create_event('Past event', -1)
        self.current = self.create_event('Event of today', 0)
        self.future = self.create_event('Future event', 1)

    def create_event(self, title, days):
        return Event.objects.create(
            title=title, category='Workshop', organizer='IT Club', location='Room 1',
            event_date=self.today + timedelta(days=days), capacity=20, description='Text',
        )

    def form_data(self, **changes):
        data = {
            'title': 'New event', 'category': 'Seminar', 'organizer': 'IT Club',
            'location': 'Room 2', 'event_date': self.today.isoformat(),
            'capacity': 10, 'description': 'Some text',
        }
        data.update(changes)
        return data

    def test_dashboard_counts(self):
        response = self.client.get('/')
        self.assertContains(response, 'Welcome to HORIZON Events')
        self.assertEqual(response.context['total_count'], 3)
        self.assertEqual(response.context['upcoming_count'], 2)
        self.assertEqual(response.context['past_count'], 1)

    def test_all_events_are_sorted_with_status(self):
        response = self.client.get('/events/')
        self.assertEqual(list(response.context['events']), [self.past, self.current, self.future])
        self.assertContains(response, '>Upcoming</span>', count=2)
        self.assertContains(response, '>Finished</span>', count=1)
        self.assertContains(response, 'default-poster.svg', count=3)

    def test_upcoming_page_filters_by_date(self):
        response = self.client.get('/events/upcoming/')
        self.assertEqual(list(response.context['events']), [self.current, self.future])

    def test_upcoming_page_when_empty(self):
        Event.objects.filter(event_date__gte=self.today).delete()
        self.assertContains(self.client.get('/events/upcoming/'), 'No upcoming events available')

    def test_details_page(self):
        self.assertContains(self.client.get(f'/events/details/{self.past.id}/'), 'Past event')
        self.assertEqual(self.client.get('/events/details/999999/').status_code, 404)

    def test_add_event_with_poster(self):
        response = self.client.post('/events/add/', self.form_data(poster=make_image()), follow=True)
        event = Event.objects.get(title='New event')
        self.assertTrue(event.poster.name.startswith('posters/'))
        self.assertContains(response, 'was created')
        self.assertContains(response, event.poster.url)

    def test_invalid_capacity_is_rejected(self):
        for capacity in (0, -5):
            response = self.client.post('/events/add/', self.form_data(capacity=capacity))
            self.assertContains(response, 'Capacity must be greater than zero.')
        self.assertEqual(Event.objects.count(), 3)

    def test_required_fields_and_fake_image(self):
        response = self.client.post('/events/add/', {})
        self.assertEqual(len(response.context['form'].errors), 7)
        fake = SimpleUploadedFile('fake.png', b'not an image', content_type='image/png')
        response = self.client.post('/events/add/', self.form_data(poster=fake))
        self.assertIn('poster', response.context['form'].errors)

    def test_edit_event(self):
        url = reverse('edit_event', args=[self.future.id])
        self.assertContains(self.client.get(url), f'value="{self.future.event_date.isoformat()}"')
        self.client.post(url, self.form_data(title='First', poster=make_image('a.png')))
        first_poster = Event.objects.get(id=self.future.id).poster
        self.client.post(url, self.form_data(title='Second', poster=make_image('b.png')))
        event = Event.objects.get(id=self.future.id)
        self.assertEqual(event.title, 'Second')
        self.assertFalse(first_poster.storage.exists(first_poster.name))
        self.assertTrue(event.poster.storage.exists(event.poster.name))

    def test_delete_only_after_post(self):
        url = reverse('delete_event', args=[self.past.id])
        self.assertContains(self.client.get(url), 'Past event')
        self.assertTrue(Event.objects.filter(id=self.past.id).exists())
        self.client.post(url)
        self.assertFalse(Event.objects.filter(id=self.past.id).exists())

    def test_admin_access(self):
        User.objects.create_superuser('boss', password='test-password')
        self.client.login(username='boss', password='test-password')
        self.assertContains(self.client.get('/admin/events/event/'), 'Future event')
