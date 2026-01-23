from datetime import date, time, timedelta

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

from .models import Webinar, Registration
from .forms import RegistrationForm, WebinarForm

User = get_user_model()


# Fixtures

@pytest.fixture
def client():
    return Client()


@pytest.fixture
def admin_user(db):
    """Create an admin user for testing."""
    user = User.objects.create_user(
        username='testadmin',
        email='admin@test.com',
        password='testpassword123',
        is_staff=True,
    )
    return user


@pytest.fixture
def authenticated_client(client, admin_user):
    """Return a client logged in as admin."""
    client.login(username='testadmin', password='testpassword123')
    return client


@pytest.fixture
def future_webinar(db):
    """Create a webinar in the future."""
    return Webinar.objects.create(
        title='Future Webinar',
        description='A test webinar in the future',
        date=date.today() + timedelta(days=7),
        time=time(19, 0),
        duration=60,
        max_participants=10,
        link='https://example.com/meeting',
    )


@pytest.fixture
def past_webinar(db):
    """Create a webinar in the past."""
    return Webinar.objects.create(
        title='Past Webinar',
        description='A test webinar in the past',
        date=date.today() - timedelta(days=1),
        time=time(19, 0),
        duration=60,
        max_participants=10,
    )


@pytest.fixture
def full_webinar(db):
    """Create a webinar that is full."""
    webinar = Webinar.objects.create(
        title='Full Webinar',
        description='A full webinar',
        date=date.today() + timedelta(days=7),
        time=time(19, 0),
        duration=60,
        max_participants=1,
    )
    Registration.objects.create(
        webinar=webinar,
        name='First User',
        email='first@example.com',
    )
    return webinar


# Model Tests

class TestWebinarModel:
    def test_webinar_creation(self, future_webinar):
        assert future_webinar.pk is not None
        assert str(future_webinar) == 'Future Webinar'

    def test_is_past_for_future_webinar(self, future_webinar):
        assert future_webinar.is_past is False

    def test_is_past_for_past_webinar(self, past_webinar):
        assert past_webinar.is_past is True

    def test_is_full_when_not_full(self, future_webinar):
        assert future_webinar.is_full is False

    def test_is_full_when_full(self, full_webinar):
        assert full_webinar.is_full is True

    def test_available_spots(self, future_webinar):
        assert future_webinar.available_spots == 10

    def test_available_spots_when_full(self, full_webinar):
        assert full_webinar.available_spots == 0

    def test_available_spots_unlimited(self, db):
        webinar = Webinar.objects.create(
            title='Unlimited Webinar',
            description='No participant limit',
            date=date.today() + timedelta(days=7),
            time=time(19, 0),
            duration=60,
            max_participants=None,
        )
        assert webinar.available_spots is None
        assert webinar.is_full is False

    def test_status_open(self, future_webinar):
        assert future_webinar.status == 'open'

    def test_status_past(self, past_webinar):
        assert past_webinar.status == 'past'

    def test_status_full(self, full_webinar):
        assert full_webinar.status == 'full'

    def test_registration_count(self, future_webinar):
        assert future_webinar.registration_count == 0
        Registration.objects.create(
            webinar=future_webinar,
            name='Test User',
            email='test@example.com',
        )
        assert future_webinar.registration_count == 1


class TestRegistrationModel:
    def test_registration_creation(self, future_webinar):
        reg = Registration.objects.create(
            webinar=future_webinar,
            name='Test User',
            email='test@example.com',
        )
        assert reg.pk is not None
        assert str(reg) == 'Test User - Future Webinar'

    def test_unique_email_per_webinar(self, future_webinar):
        Registration.objects.create(
            webinar=future_webinar,
            name='User 1',
            email='same@example.com',
        )
        with pytest.raises(Exception):  # IntegrityError
            Registration.objects.create(
                webinar=future_webinar,
                name='User 2',
                email='same@example.com',
            )

    def test_same_email_different_webinars(self, future_webinar, past_webinar):
        Registration.objects.create(
            webinar=future_webinar,
            name='User',
            email='same@example.com',
        )
        reg2 = Registration.objects.create(
            webinar=past_webinar,
            name='User',
            email='same@example.com',
        )
        assert reg2.pk is not None


# Form Tests

class TestRegistrationForm:
    def test_valid_form(self):
        form = RegistrationForm(data={
            'name': 'Test User',
            'email': 'test@example.com',
        })
        assert form.is_valid()

    def test_invalid_email(self):
        form = RegistrationForm(data={
            'name': 'Test User',
            'email': 'invalid-email',
        })
        assert not form.is_valid()
        assert 'email' in form.errors

    def test_missing_name(self):
        form = RegistrationForm(data={
            'email': 'test@example.com',
        })
        assert not form.is_valid()
        assert 'name' in form.errors


class TestWebinarForm:
    def test_valid_form(self):
        form = WebinarForm(data={
            'title': 'Test Webinar',
            'description': 'Test description',
            'date': date.today() + timedelta(days=7),
            'time': '19:00',
            'duration': 60,
            'max_participants': 100,
            'link': 'https://example.com',
        })
        assert form.is_valid()

    def test_missing_required_fields(self):
        form = WebinarForm(data={})
        assert not form.is_valid()
        assert 'title' in form.errors
        assert 'description' in form.errors
        assert 'date' in form.errors
        assert 'time' in form.errors
        assert 'duration' in form.errors


# View Tests - Public

class TestWebinarListView:
    def test_list_view_returns_200(self, client, db):
        response = client.get(reverse('webinar_list'))
        assert response.status_code == 200

    def test_list_shows_future_webinars(self, client, future_webinar):
        response = client.get(reverse('webinar_list'))
        assert future_webinar.title in response.content.decode()

    def test_list_hides_past_webinars(self, client, past_webinar):
        response = client.get(reverse('webinar_list'))
        assert past_webinar.title not in response.content.decode()


class TestWebinarDetailView:
    def test_detail_view_returns_200(self, client, future_webinar):
        response = client.get(reverse('webinar_detail', args=[future_webinar.pk]))
        assert response.status_code == 200

    def test_detail_shows_webinar_info(self, client, future_webinar):
        response = client.get(reverse('webinar_detail', args=[future_webinar.pk]))
        content = response.content.decode()
        assert future_webinar.title in content
        assert future_webinar.description in content

    def test_detail_404_for_nonexistent(self, client, db):
        response = client.get(reverse('webinar_detail', args=[99999]))
        assert response.status_code == 404


class TestRegistrationView:
    def test_registration_success(self, client, future_webinar):
        response = client.post(
            reverse('register', args=[future_webinar.pk]),
            data={'name': 'Test User', 'email': 'test@example.com'},
        )
        assert response.status_code == 200
        assert Registration.objects.filter(
            webinar=future_webinar,
            email='test@example.com',
        ).exists()

    def test_registration_normalizes_email(self, client, future_webinar):
        client.post(
            reverse('register', args=[future_webinar.pk]),
            data={'name': 'Test User', 'email': 'TEST@EXAMPLE.COM'},
        )
        reg = Registration.objects.get(webinar=future_webinar)
        assert reg.email == 'test@example.com'

    def test_registration_fails_for_past_webinar(self, client, past_webinar):
        response = client.post(
            reverse('register', args=[past_webinar.pk]),
            data={'name': 'Test User', 'email': 'test@example.com'},
        )
        assert response.status_code == 200
        assert not Registration.objects.filter(webinar=past_webinar).exists()

    def test_registration_fails_for_full_webinar(self, client, full_webinar):
        response = client.post(
            reverse('register', args=[full_webinar.pk]),
            data={'name': 'Test User', 'email': 'new@example.com'},
        )
        assert response.status_code == 200
        assert full_webinar.registration_count == 1  # Still only 1

    @pytest.mark.django_db(transaction=True)
    def test_duplicate_registration_fails(self, client, db):
        # Create webinar and registration within the same transaction context
        webinar = Webinar.objects.create(
            title='Test Webinar',
            description='Test',
            date=date.today() + timedelta(days=7),
            time=time(19, 0),
            duration=60,
            max_participants=10,
        )
        Registration.objects.create(
            webinar=webinar,
            name='Existing',
            email='test@example.com',
        )
        response = client.post(
            reverse('register', args=[webinar.pk]),
            data={'name': 'Test User', 'email': 'test@example.com'},
        )
        assert response.status_code == 200
        # Check error message is shown
        assert 'уже зарегистрирован' in response.content.decode()

    def test_get_request_not_allowed(self, client, future_webinar):
        response = client.get(reverse('register', args=[future_webinar.pk]))
        assert response.status_code == 405


class TestCalendarDownload:
    def test_ics_download(self, client, future_webinar):
        response = client.get(reverse('download_ics', args=[future_webinar.pk]))
        assert response.status_code == 200
        assert response['Content-Type'] == 'text/calendar; charset=utf-8'
        assert 'attachment' in response['Content-Disposition']

    def test_google_calendar_redirect(self, client, future_webinar):
        response = client.get(reverse('google_calendar_url', args=[future_webinar.pk]))
        assert response.status_code == 302
        assert 'calendar.google.com' in response.url


# View Tests - Admin

class TestAdminLogin:
    def test_login_page_renders(self, client, db):
        response = client.get(reverse('admin_login'))
        assert response.status_code == 200

    def test_login_success(self, client, admin_user):
        response = client.post(reverse('admin_login'), {
            'username': 'testadmin',
            'password': 'testpassword123',
        })
        assert response.status_code == 302
        assert response.url == reverse('admin_dashboard')

    def test_login_fails_for_non_staff(self, client, db):
        User.objects.create_user(
            username='regular',
            password='password123',
            is_staff=False,
        )
        response = client.post(reverse('admin_login'), {
            'username': 'regular',
            'password': 'password123',
        })
        assert response.status_code == 200  # Stays on login page


class TestAdminDashboard:
    def test_dashboard_requires_login(self, client, db):
        response = client.get(reverse('admin_dashboard'))
        assert response.status_code == 302  # Redirect to login

    def test_dashboard_accessible_when_logged_in(self, authenticated_client):
        response = authenticated_client.get(reverse('admin_dashboard'))
        assert response.status_code == 200


class TestAdminWebinarCreate:
    def test_create_requires_login(self, client, db):
        response = client.get(reverse('admin_webinar_create'))
        assert response.status_code == 302

    def test_create_form_renders(self, authenticated_client):
        response = authenticated_client.get(reverse('admin_webinar_create'))
        assert response.status_code == 200

    def test_create_webinar_success(self, authenticated_client):
        response = authenticated_client.post(reverse('admin_webinar_create'), {
            'title': 'New Webinar',
            'description': 'Description',
            'date': date.today() + timedelta(days=7),
            'time': '19:00',
            'duration': 60,
        })
        assert response.status_code == 302
        assert Webinar.objects.filter(title='New Webinar').exists()


class TestAdminWebinarEdit:
    def test_edit_requires_login(self, client, future_webinar):
        response = client.get(reverse('admin_webinar_edit', args=[future_webinar.pk]))
        assert response.status_code == 302

    def test_edit_form_renders(self, authenticated_client, future_webinar):
        response = authenticated_client.get(reverse('admin_webinar_edit', args=[future_webinar.pk]))
        assert response.status_code == 200

    def test_edit_webinar_success(self, authenticated_client, future_webinar):
        response = authenticated_client.post(
            reverse('admin_webinar_edit', args=[future_webinar.pk]),
            {
                'title': 'Updated Title',
                'description': future_webinar.description,
                'date': future_webinar.date,
                'time': future_webinar.time,
                'duration': future_webinar.duration,
            }
        )
        assert response.status_code == 302
        future_webinar.refresh_from_db()
        assert future_webinar.title == 'Updated Title'


class TestAdminWebinarDelete:
    def test_delete_requires_login(self, client, future_webinar):
        response = client.delete(reverse('admin_webinar_delete', args=[future_webinar.pk]))
        assert response.status_code == 302

    def test_delete_webinar_success(self, authenticated_client, future_webinar):
        pk = future_webinar.pk
        response = authenticated_client.delete(reverse('admin_webinar_delete', args=[pk]))
        assert response.status_code == 200
        assert not Webinar.objects.filter(pk=pk).exists()


class TestAdminExportCSV:
    def test_export_requires_login(self, client, future_webinar):
        response = client.get(reverse('admin_export_csv', args=[future_webinar.pk]))
        assert response.status_code == 302

    def test_export_csv_success(self, authenticated_client, future_webinar):
        Registration.objects.create(
            webinar=future_webinar,
            name='Test User',
            email='test@example.com',
        )
        response = authenticated_client.get(reverse('admin_export_csv', args=[future_webinar.pk]))
        assert response.status_code == 200
        assert response['Content-Type'] == 'text/csv; charset=utf-8'
        content = response.content.decode('utf-8-sig')
        assert 'Test User' in content
        assert 'test@example.com' in content
