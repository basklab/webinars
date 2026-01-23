from datetime import date, timedelta, datetime
import random

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone

from webinars.models import Webinar, Registration

User = get_user_model()

# Test admin credentials
TEST_ADMIN_USERNAME = 'admin'
TEST_ADMIN_PASSWORD = 'admin'


class Command(BaseCommand):
    help = 'Seed the database with sample webinars and registrations'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')

        # Create test admin user
        user, created = User.objects.get_or_create(
            username=TEST_ADMIN_USERNAME,
            defaults={
                'is_staff': True,
                'is_superuser': True,
                'email': 'admin@example.com',
            }
        )
        if created:
            user.set_password(TEST_ADMIN_PASSWORD)
            user.save()
            self.stdout.write(f'Created test admin user: {TEST_ADMIN_USERNAME}/{TEST_ADMIN_PASSWORD}')
        else:
            self.stdout.write(f'Test admin user already exists: {TEST_ADMIN_USERNAME}')

        # Clear existing data
        Registration.objects.all().delete()
        Webinar.objects.all().delete()

        today = date.today()
        tomorrow = today + timedelta(days=1)
        next_week = today + timedelta(days=7)
        in_2_weeks = today + timedelta(days=14)
        yesterday = today - timedelta(days=1)

        # Create webinars
        webinar1 = Webinar.objects.create(
            title='Введение в React 19',
            description='Узнайте о новых возможностях React 19: Server Components, Actions, новые хуки use() и useFormStatus(). Разберём практические примеры и лучшие практики миграции с предыдущих версий.',
            date=tomorrow,
            time='19:00',
            duration=90,
            max_participants=100,
            link='https://zoom.us/j/123456789',
        )

        webinar2 = Webinar.objects.create(
            title='TypeScript для продвинутых',
            description='Глубокое погружение в систему типов TypeScript. Условные типы, mapped types, template literal types, infer и другие продвинутые техники. После вебинара вы сможете писать сложные типы как профи.',
            date=next_week,
            time='18:00',
            duration=120,
            max_participants=50,
            link='https://meet.google.com/abc-defg-hij',
        )

        webinar3 = Webinar.objects.create(
            title='Архитектура современных веб-приложений',
            description='Обсудим микрофронтенды, монорепозитории, Server-Side Rendering vs Static Generation, Edge Computing. Как выбрать правильную архитектуру для вашего проекта.',
            date=in_2_weeks,
            time='17:00',
            duration=60,
            max_participants=None,
            link='',
        )

        webinar4 = Webinar.objects.create(
            title='Основы Next.js (прошедший)',
            description='Вводный вебинар по Next.js 14. App Router, Server Components, Data Fetching.',
            date=yesterday,
            time='19:00',
            duration=90,
            max_participants=30,
            link='https://zoom.us/j/987654321',
        )

        self.stdout.write(f'Created webinars: {webinar1.title}, {webinar2.title}, {webinar3.title}, {webinar4.title}')

        # Mock users
        mock_users = [
            {'name': 'Алексей Иванов', 'email': 'alexey@example.com'},
            {'name': 'Мария Петрова', 'email': 'maria@example.com'},
            {'name': 'Дмитрий Сидоров', 'email': 'dmitry@example.com'},
            {'name': 'Елена Козлова', 'email': 'elena@example.com'},
            {'name': 'Андрей Новиков', 'email': 'andrey@example.com'},
            {'name': 'Ольга Морозова', 'email': 'olga@example.com'},
            {'name': 'Сергей Волков', 'email': 'sergey@example.com'},
            {'name': 'Анна Соколова', 'email': 'anna@example.com'},
            {'name': 'Игорь Лебедев', 'email': 'igor@example.com'},
            {'name': 'Наталья Кузнецова', 'email': 'natalia@example.com'},
        ]

        now = timezone.now()

        # Register users for webinar 1 (React 19) - 7 registrations
        for i in range(7):
            Registration.objects.create(
                webinar=webinar1,
                name=mock_users[i]['name'],
                email=mock_users[i]['email'],
            )

        # Register users for webinar 2 (TypeScript) - 4 registrations
        for i in range(2, 6):
            Registration.objects.create(
                webinar=webinar2,
                name=mock_users[i]['name'],
                email=mock_users[i]['email'],
            )

        # Register users for webinar 3 (Architecture) - 3 registrations
        for i in range(3):
            Registration.objects.create(
                webinar=webinar3,
                name=mock_users[i]['name'],
                email=mock_users[i]['email'],
            )

        # Register users for past webinar - 5 registrations
        for i in range(5, 10):
            Registration.objects.create(
                webinar=webinar4,
                name=mock_users[i]['name'],
                email=mock_users[i]['email'],
            )

        self.stdout.write('Created registrations for all webinars')
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('Seed completed!'))
        self.stdout.write('')
        self.stdout.write('Summary:')
        self.stdout.write(f'- Webinar 1 (React 19): {webinar1.registration_count} registrations')
        self.stdout.write(f'- Webinar 2 (TypeScript): {webinar2.registration_count} registrations')
        self.stdout.write(f'- Webinar 3 (Architecture): {webinar3.registration_count} registrations')
        self.stdout.write(f'- Webinar 4 (Past - Next.js): {webinar4.registration_count} registrations')
