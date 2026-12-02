from django.test import TestCase
from django.urls import reverse
from .models import Dish


class PotluckTests(TestCase):
    def test_home(self):
        self.assertContains(self.client.get(reverse('root')), 'Welcome to the potluck!')

    def test_signup(self):
        self.assertEqual(self.client.get(reverse('signup')).status_code, 200)
        response = self.client.post(reverse('signup'), {'name': 'Test Guest', 'dish': 'Salad', 'category': 'Side Dish'}, follow=True)
        self.assertEqual(Dish.objects.count(), 1)
        self.assertContains(response, 'Salad')

    def test_invalid_signup(self):
        self.client.post(reverse('signup'), {'name': '', 'dish': '', 'category': 'Other'})
        self.assertEqual(Dish.objects.count(), 0)
