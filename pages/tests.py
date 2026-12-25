from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import Dish, Potluck


class PotluckTests(TestCase):
    def setUp(self):
        self.potluck = Potluck.objects.get(title='Community Potluck')
        self.menu = reverse('potluck_menu', args=[self.potluck.pk])
        self.user = User.objects.create_user(username='guest')
        self.admin = User.objects.create_superuser(username='admin', password='admin')
        self.potluck.members.add(self.user)

    def test_dashboard_and_menu(self):
        response = self.client.get(reverse('root'))
        self.assertContains(response, 'Better together.')
        self.assertNotContains(response, 'Community Potluck')
        self.assertRedirects(self.client.get(self.menu), '/login/?next=' + self.menu)
        self.client.force_login(self.user)
        response = self.client.get(reverse('root'))
        self.assertContains(response, 'Bring Dish')
        self.assertNotContains(response, '>Menu</a>')
        self.assertNotContains(response, 'Add Potluck')
        self.assertRedirects(self.client.get(reverse('home')), reverse('root'))
        self.assertContains(self.client.get(self.menu), 'Community Potluck')

    def test_signup(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('signup')).status_code, 200)
        response = self.client.post(reverse('signup'), {
            'potluck': self.potluck.pk, 'name': 'Test Guest',
            'dish': 'Salad', 'category': 'Side Dish'
        }, follow=True)
        self.assertEqual(Dish.objects.count(), 1)
        self.assertEqual(Dish.objects.get().owner, self.user)
        self.assertContains(response, 'Salad')

    def test_invalid_signup(self):
        self.client.force_login(self.user)
        self.client.post(reverse('signup'), {'potluck': self.potluck.pk, 'name': '', 'dish': '', 'category': 'Other'})
        self.assertEqual(Dish.objects.count(), 0)

    def test_guest_cannot_add_dish(self):
        self.assertRedirects(self.client.get(reverse('signup')), '/login/?next=/signup/')
        self.client.post(reverse('signup'), {'potluck': self.potluck.pk, 'name': 'Guest', 'dish': 'Salad', 'category': 'Side Dish'})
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

    def test_admin_creates_and_deletes_potluck(self):
        self.assertRedirects(self.client.post(reverse('login'), {'username': 'admin', 'password': 'admin'}), reverse('root'))
        self.assertContains(self.client.get(reverse('root')), 'Add Potluck')
        response = self.client.post(reverse('add_potluck'), {'title': 'Office Lunch', 'description': 'Friday'})
        self.assertRedirects(response, reverse('root'))
        new_potluck = Potluck.objects.get(title='Office Lunch')
        dish = Dish.objects.create(potluck=new_potluck, name='A', dish='Cake', category='Dessert')
        self.assertNotContains(self.client.get(self.menu), 'Cake')
        self.assertContains(self.client.get(reverse('potluck_menu', args=[new_potluck.pk])), 'Cake')
        delete_url = reverse('delete_potluck', args=[new_potluck.pk])
        self.assertContains(self.client.get(delete_url), 'permanently deleted')
        self.assertTrue(Potluck.objects.filter(pk=new_potluck.pk).exists())
        self.assertRedirects(self.client.post(delete_url), reverse('root'))
        self.assertFalse(Potluck.objects.filter(pk=new_potluck.pk).exists())
        self.assertFalse(Dish.objects.filter(pk=dish.pk).exists())
        self.assertTrue(Potluck.objects.filter(pk=self.potluck.pk).exists())

    def test_regular_user_cannot_manage_potlucks(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(reverse('add_potluck'), {'title': 'Unauthorized'}).status_code, 403)
        self.assertEqual(self.client.post(reverse('delete_potluck', args=[self.potluck.pk])).status_code, 403)
        self.assertEqual(Potluck.objects.count(), 1)

    def test_dish_edit_and_delete_permissions(self):
        dish = Dish.objects.create(potluck=self.potluck, owner=self.user, name='Guest', dish='Soup', category='Main Dish')
        edit_url = reverse('edit_dish', args=[dish.pk])
        delete_url = reverse('delete_dish', args=[dish.pk])
        other = User.objects.create_user(username='other')
        self.potluck.members.add(other)
        self.client.force_login(other)
        self.assertEqual(self.client.post(edit_url, {'dish': 'Unauthorized'}).status_code, 404)
        self.assertEqual(self.client.post(delete_url).status_code, 404)
        self.assertNotContains(self.client.get(self.menu), edit_url)
        self.client.force_login(self.user)
        self.assertContains(self.client.get(self.menu), edit_url)
        self.assertRedirects(self.client.post(edit_url, {'name': 'Guest', 'dish': 'Salad', 'category': 'Side Dish'}), self.menu)
        dish.refresh_from_db()
        self.assertEqual(dish.dish, 'Salad')
        self.client.get(delete_url)
        self.assertTrue(Dish.objects.filter(pk=dish.pk).exists())
        self.assertRedirects(self.client.post(delete_url), self.menu)
        self.assertFalse(Dish.objects.filter(pk=dish.pk).exists())

    def test_admin_manages_legacy_and_other_dishes(self):
        dish = Dish.objects.create(potluck=self.potluck, name='Legacy', dish='Pie', category='Dessert')
        self.client.force_login(self.admin)
        self.assertRedirects(self.client.post(reverse('edit_dish', args=[dish.pk]), {
            'name': 'Legacy', 'dish': 'Cookies', 'category': 'Dessert'}), self.menu)
        dish.refresh_from_db()
        self.assertEqual(dish.dish, 'Cookies')
        self.assertRedirects(self.client.post(reverse('delete_dish', args=[dish.pk])), self.menu)

    def test_no_potlucks(self):
        Potluck.objects.all().delete()
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(reverse('root')), 'No potlucks')
        self.assertRedirects(self.client.get(reverse('home')), reverse('root'))


    def test_manage_members(self):
        newcomer = User.objects.create_user(username='newcomer')
        url = reverse('manage_members', args=[self.potluck.pk])
        self.client.force_login(self.admin)
        response = self.client.get(url)
        self.assertContains(response, 'newcomer')
        self.assertContains(response, 'Not added')
        self.assertRedirects(self.client.post(url, {'member': newcomer.pk, 'action': 'add'}), url)
        self.assertTrue(self.potluck.members.filter(pk=newcomer.pk).exists())
        self.client.force_login(newcomer)
        self.assertContains(self.client.get(reverse('root')), 'Community Potluck')
        self.assertContains(self.client.get(self.menu), 'Community Potluck')
        response = self.client.post(reverse('signup'), {
            'potluck': self.potluck.pk, 'name': 'Newcomer', 'dish': 'Soup', 'category': 'Main Dish'
        })
        self.assertRedirects(response, self.menu)
        dish = Dish.objects.get(owner=newcomer)
        self.client.force_login(self.admin)
        self.assertRedirects(self.client.post(url, {'member': newcomer.pk, 'action': 'remove'}), url)
        self.client.force_login(newcomer)
        self.assertNotContains(self.client.get(reverse('root')), 'Community Potluck')
        self.assertEqual(self.client.get(self.menu).status_code, 404)
        self.assertEqual(self.client.get(reverse('edit_dish', args=[dish.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('delete_dish', args=[dish.pk])).status_code, 404)
        self.assertTrue(Dish.objects.filter(pk=dish.pk).exists())
        self.assertContains(self.client.get(reverse('signup')), 'no assigned potlucks')

    def test_unassigned_event_is_private(self):
        other = Potluck.objects.create(title='Private office event')
        private_menu = reverse('potluck_menu', args=[other.pk])
        self.client.force_login(self.user)
        self.assertNotContains(self.client.get(reverse('root')), other.title)
        self.assertEqual(self.client.get(private_menu).status_code, 404)
        self.assertNotContains(self.client.get(reverse('signup')), other.title)
        self.client.post(reverse('signup'), {
            'potluck': other.pk, 'name': 'Guest', 'dish': 'Cake', 'category': 'Dessert'
        })
        self.assertEqual(Dish.objects.count(), 0)
        other.members.add(self.user)
        self.assertContains(self.client.get(reverse('root')), other.title)
        self.assertContains(self.client.get(reverse('signup')), other.title)
        self.assertContains(self.client.get(private_menu), other.title)

    def test_membership_management_is_admin_only(self):
        url = reverse('manage_members', args=[self.potluck.pk])
        self.assertRedirects(self.client.get(url), '/login/?next=' + url)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.client.post(url, {'member': self.user.pk, 'action': 'remove'}).status_code, 403)
        self.assertTrue(self.potluck.members.filter(pk=self.user.pk).exists())
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(url, {'member': 'bad', 'action': 'add'}).status_code, 400)
        self.assertEqual(self.client.post(url, {'member': self.admin.pk, 'action': 'add'}).status_code, 404)
