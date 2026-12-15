from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import Dish


class PotluckTests(TestCase):
    def test_dashboard(self):
        self.assertContains(self.client.get(reverse('root')), 'Better together.')

    def test_home(self):
        self.assertContains(self.client.get(reverse('home')), 'Community Potluck')

    def test_signup(self):
        self.client.force_login(User.objects.create_user(username="guest"))
        self.assertEqual(self.client.get(reverse('signup')).status_code, 200)
        response = self.client.post(reverse('signup'), {'name': 'Test Guest', 'dish': 'Salad', 'category': 'Side Dish'}, follow=True)
        self.assertEqual(Dish.objects.count(), 1)
        self.assertContains(response, 'Salad')

    def test_invalid_signup(self):
        self.client.force_login(User.objects.create_user(username="guest"))
        self.client.post(reverse('signup'), {'name': '', 'dish': '', 'category': 'Other'})
        self.assertEqual(Dish.objects.count(), 0)

    def test_guest_cannot_add_dish(self):
        self.assertRedirects(self.client.get(reverse('signup')), '/login/?next=/signup/')
        self.client.post(reverse('signup'), {'name': 'Guest', 'dish': 'Salad', 'category': 'Side Dish'})
        self.assertEqual(Dish.objects.count(), 0)

    def test_register_login_logout(self):
        password = 'Potluck-test-482!'
        response = self.client.post(reverse('register'), {'username': 'newguest', 'password1': password, 'password2': password})
        self.assertRedirects(response, reverse('login'))
        self.assertTrue(User.objects.get(username='newguest').check_password(password))
        self.assertRedirects(self.client.post(reverse('login'), {'username': 'newguest', 'password': password}), reverse('root'))
        self.assertEqual(self.client.get(reverse('signup')).status_code, 200)
        self.assertRedirects(self.client.post(reverse('logout')), reverse('root'))
        self.assertNotIn('_auth_user_id', self.client.session)
