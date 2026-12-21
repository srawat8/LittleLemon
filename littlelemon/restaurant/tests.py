import json
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from .models import Booking, MenuItem

User = get_user_model()


class RestaurantApiTests(APITestCase):
    def test_home_and_booking_pages_render(self):
        home_response = self.client.get('/')
        self.assertEqual(home_response.status_code, status.HTTP_200_OK)
        self.assertContains(home_response, 'href="/menu/">See our menu</a>')
        self.assertContains(home_response, 'href="/book/" class="cta">Book now</a>')
        menu_response = self.client.get('/menu/')
        self.assertEqual(menu_response.status_code, status.HTTP_200_OK)
        self.assertContains(menu_response, 'id="menu-list"')
        self.assertContains(menu_response, 'class="menu-grid"')
        self.assertContains(menu_response, 'data-image-root="/static/img/"')
        response = self.client.get('/book/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertContains(response, 'id="reservation-section" hidden')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')

    def test_white_noise_serves_site_static_assets(self):
        for asset_path in (
            '/static/img/head_chef.jpg',
            '/static/img/logo_footer.png',
            '/static/img/favicon.ico',
        ):
            with self.subTest(asset_path=asset_path):
                response = self.client.get(asset_path)
                self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_registration_creates_user_and_returns_token(self):
        response = self.client.post(
            '/api/registration/',
            {'username': 'dinah', 'email': 'dinah@example.com', 'password': 'SafePass123!'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='dinah').exists())
        self.assertTrue(response.data['token'])

    def test_registration_works_with_an_existing_session_without_csrf_token(self):
        user = User.objects.create_user(username='returning', password='SafePass123!')
        client = APIClient(enforce_csrf_checks=True)
        client.force_login(user)

        response = client.post(
            '/api/registration/',
            {'username': 'new_diner', 'email': '', 'password': 'SafePass456!'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_token_login_works_with_an_existing_session_without_csrf_token(self):
        user = User.objects.create_user(username='returning', password='SafePass123!')
        client = APIClient(enforce_csrf_checks=True)
        client.force_login(user)

        response = client.post(
            '/api/token-auth/',
            {'username': 'returning', 'password': 'SafePass123!'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['token'])

    def test_browser_session_login_requires_csrf_and_can_create_booking(self):
        user = User.objects.create_user(username='browser_diner', password='SafePass123!')
        client = APIClient(enforce_csrf_checks=True)
        client.get('/book/')
        csrf_token = client.cookies['csrftoken'].value

        rejected_login = client.post(
            '/web/login/',
            {'username': 'browser_diner', 'password': 'SafePass123!'},
        )
        self.assertEqual(rejected_login.status_code, status.HTTP_403_FORBIDDEN)

        login_response = client.post(
            '/web/login/',
            {'username': 'browser_diner', 'password': 'SafePass123!'},
            HTTP_X_CSRFTOKEN=csrf_token,
        )
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        login_data = json.loads(login_response.content)
        self.assertEqual(login_data['username'], 'browser_diner')
        self.assertNotIn('token', login_data)
        self.assertIn('sessionid', client.cookies)
        self.assertTrue(client.cookies['sessionid']['httponly'])

        booking = client.post(
            '/api/bookings/',
            {
                'name': 'Browser Diner',
                'no_of_guests': 2,
                'booking_date': (timezone.now() + timedelta(days=1)).isoformat(),
            },
            format='json',
            HTTP_X_CSRFTOKEN=login_data['csrf_token'],
        )
        self.assertEqual(booking.status_code, status.HTTP_201_CREATED)
        self.assertEqual(booking.data['user'], user.pk)

        logout = client.post(
            '/web/logout/',
            HTTP_X_CSRFTOKEN=login_data['csrf_token'],
        )
        self.assertEqual(logout.status_code, status.HTTP_200_OK)
        self.assertEqual(client.get('/web/session/').status_code, status.HTTP_401_UNAUTHORIZED)

    def test_djoser_registration_login_and_logout(self):
        registration = self.client.post(
            '/auth/users/',
            {'username': 'djoser_diner', 'email': 'djoser@example.com', 'password': 'SafePass123!'},
            format='json',
        )
        self.assertEqual(registration.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='djoser_diner').exists())

        login = self.client.post(
            '/auth/token/login/',
            {'username': 'djoser_diner', 'password': 'SafePass123!'},
            format='json',
        )
        self.assertEqual(login.status_code, status.HTTP_200_OK)
        token = login.data['auth_token']

        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token}')
        self.assertEqual(self.client.get('/auth/users/me/').status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get('/api/bookings/').status_code, status.HTTP_200_OK)
        booking = self.client.post(
            '/api/bookings/',
            {
                'name': 'Djoser Diner',
                'no_of_guests': 2,
                'booking_date': (timezone.now() + timedelta(days=1)).isoformat(),
            },
            format='json',
        )
        self.assertEqual(booking.status_code, status.HTTP_201_CREATED)
        self.assertEqual(booking.data['user'], User.objects.get(username='djoser_diner').pk)

        profile = self.client.patch(
            '/auth/users/me/',
            {'email': 'updated@example.com'},
            format='json',
        )
        self.assertEqual(profile.status_code, status.HTTP_200_OK)
        self.assertEqual(profile.data['email'], 'updated@example.com')

        password_change = self.client.post(
            '/auth/users/set_password/',
            {'current_password': 'SafePass123!', 'new_password': 'SaferPass456!'},
            format='json',
        )
        self.assertEqual(password_change.status_code, status.HTTP_204_NO_CONTENT)

        logout = self.client.post('/auth/token/logout/')
        self.assertEqual(logout.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(self.client.get('/api/bookings/').status_code, status.HTTP_401_UNAUTHORIZED)
        self.client.credentials()
        relogin = self.client.post(
            '/auth/token/login/',
            {'username': 'djoser_diner', 'password': 'SaferPass456!'},
            format='json',
        )
        self.assertEqual(relogin.status_code, status.HTTP_200_OK)

    def test_browsable_api_login_redirects_to_home(self):
        User.objects.create_user(username='manager', password='SafePass123!')

        response = self.client.post(
            '/api-auth/login/',
            {'username': 'manager', 'password': 'SafePass123!'},
        )

        self.assertRedirects(response, '/')

    def test_booking_requires_authentication_and_is_scoped_to_owner(self):
        owner = User.objects.create_user(username='owner', password='SafePass123!')
        other_user = User.objects.create_user(username='other', password='SafePass123!')
        booking = Booking.objects.create(
            name='Owner',
            no_of_guests=2,
            booking_date=timezone.now() + timedelta(days=1),
            user=owner,
        )

        self.assertEqual(self.client.get('/api/bookings/').status_code, status.HTTP_401_UNAUTHORIZED)
        self.client.force_authenticate(user=other_user)
        self.assertEqual(self.client.get('/api/bookings/').data, [])
        self.assertEqual(
            self.client.get(f'/api/bookings/{booking.pk}/').status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_booking_creation_rejects_past_date(self):
        user = User.objects.create_user(username='guest', password='SafePass123!')
        self.client.force_authenticate(user=user)

        response = self.client.post(
            '/api/bookings/',
            {
                'name': 'Guest',
                'no_of_guests': 2,
                'booking_date': (timezone.now() - timedelta(days=1)).isoformat(),
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('booking_date', response.data)

    def test_authenticated_user_can_create_booking(self):
        user = User.objects.create_user(username='guest', password='SafePass123!')
        self.client.force_authenticate(user=user)

        response = self.client.post(
            '/api/bookings/',
            {
                'name': 'Guest',
                'no_of_guests': 2,
                'booking_date': (timezone.now() + timedelta(days=1)).isoformat(),
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['user'], user.pk)

    def test_menu_is_public_but_only_staff_can_change_it(self):
        item = MenuItem.objects.create(title='Greek salad', price='12.50', inventory=20)
        MenuItem.objects.create(title='Lemon dessert', price='6.50', inventory=12)
        menu_response = self.client.get('/api/menu-items/')
        self.assertEqual(menu_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(menu_response.data), 2)

        regular_user = User.objects.create_user(username='diners', password='SafePass123!')
        self.client.force_authenticate(user=regular_user)
        response = self.client.post(
            '/api/menu-items/',
            {'title': 'Soup', 'price': '8.00', 'inventory': 10},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(MenuItem.objects.count(), 2)

        staff_user = User.objects.create_user(
            username='manager', password='SafePass123!', is_staff=True
        )
        self.client.force_authenticate(user=staff_user)
        response = self.client.patch(
            f'/api/menu-items/{item.pk}/',
            {'inventory': 12},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        item.refresh_from_db()
        self.assertEqual(item.inventory, 12)

    def test_staff_can_manage_menu_items_in_admin(self):
        admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='SafePass123!',
        )
        self.client.force_login(admin_user)

        response = self.client.get('/admin/restaurant/menuitem/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertContains(response, 'Add menu item')
