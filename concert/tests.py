from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase

from concert.models import Concert


class PageTests(TestCase):
    @patch("concert.views.req.get")
    def test_songs_and_photos(self, get):
        get.return_value.json.return_value = {"songs": [{"id": 1, "title": "A song", "lyrics": "la"}]}
        self.assertContains(self.client.get("/songs/"), "A song")
        get.return_value.json.return_value = {"id": 1, "pic_url": "x.png", "event_city": "Naples"}
        self.assertContains(self.client.get("/photos/"), "Naples")

    def test_signup_then_concerts(self):
        self.assertRedirects(self.client.get("/concerts/"), "/login/")
        self.client.post("/signup/", {"username": "u1", "password": "test-pass"})
        self.assertTrue(User.objects.filter(username="u1").exists())
        Concert.objects.create(concert_name="Coachella 2023", duration=72, city="Indio", date="2023-04-14")
        self.assertContains(self.client.get("/concerts/"), "Coachella 2023")
