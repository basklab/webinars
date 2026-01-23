"""Seed database with sample data."""
from datetime import datetime, timedelta
from app.database import SessionLocal, init_db
from app.models import Webinar, Registration

# Sample webinars
WEBINARS = [
    {
        "title": "Введение в React 19",
        "description": "Изучите основы React 19 и его новые возможности. Мы рассмотрим компоненты, хуки, состояние и современные паттерны разработки.",
        "days_from_now": 1,
        "time": "19:00",
        "duration": 90,
        "max_participants": 100,
        "link": "https://zoom.us/j/123456789",
        "registrations": [
            {"name": "Иван Петров", "email": "ivan@example.com"},
            {"name": "Мария Сидорова", "email": "maria@example.com"},
            {"name": "Алексей Козлов", "email": "alex@example.com"},
            {"name": "Елена Новикова", "email": "elena@example.com"},
            {"name": "Дмитрий Волков", "email": "dmitry@example.com"},
            {"name": "Анна Морозова", "email": "anna@example.com"},
            {"name": "Сергей Лебедев", "email": "sergey@example.com"},
        ]
    },
    {
        "title": "Продвинутый TypeScript",
        "description": "Глубокое погружение в TypeScript: дженерики, условные типы, утилитарные типы и практические паттерны для больших проектов.",
        "days_from_now": 7,
        "time": "18:00",
        "duration": 120,
        "max_participants": 50,
        "link": "https://meet.google.com/abc-defg-hij",
        "registrations": [
            {"name": "Ольга Смирнова", "email": "olga@example.com"},
            {"name": "Павел Федоров", "email": "pavel@example.com"},
            {"name": "Наталья Орлова", "email": "natasha@example.com"},
            {"name": "Михаил Попов", "email": "mikhail@example.com"},
        ]
    },
    {
        "title": "Архитектура современных веб-приложений",
        "description": "Обзор современных архитектурных паттернов: микросервисы, serverless, edge computing. Когда какой подход выбрать и почему.",
        "days_from_now": 14,
        "time": "17:00",
        "duration": 60,
        "max_participants": None,
        "link": None,
        "registrations": [
            {"name": "Владимир Кузнецов", "email": "vladimir@example.com"},
            {"name": "Татьяна Соколова", "email": "tatyana@example.com"},
            {"name": "Артём Захаров", "email": "artem@example.com"},
        ]
    },
    {
        "title": "Основы Next.js",
        "description": "Вводный вебинар по Next.js. Разберём основные концепции: маршрутизация, серверные компоненты, API routes.",
        "days_from_now": -3,  # Past webinar
        "time": "19:00",
        "duration": 90,
        "max_participants": 30,
        "link": "https://zoom.us/j/987654321",
        "registrations": [
            {"name": "Юлия Васильева", "email": "yulia@example.com"},
            {"name": "Роман Николаев", "email": "roman@example.com"},
            {"name": "Ксения Павлова", "email": "ksenia@example.com"},
            {"name": "Андрей Егоров", "email": "andrey@example.com"},
            {"name": "Виктория Белова", "email": "viktoria@example.com"},
        ]
    },
]


def seed_database():
    init_db()
    db = SessionLocal()

    try:
        # Clear existing data
        db.query(Registration).delete()
        db.query(Webinar).delete()
        db.commit()

        # Create webinars and registrations
        for data in WEBINARS:
            webinar_date = datetime.now() + timedelta(days=data["days_from_now"])

            webinar = Webinar(
                title=data["title"],
                description=data["description"],
                date=webinar_date.strftime("%Y-%m-%d"),
                time=data["time"],
                duration=data["duration"],
                max_participants=data["max_participants"],
                link=data["link"],
            )
            db.add(webinar)
            db.flush()  # Get the ID

            for reg_data in data["registrations"]:
                registration = Registration(
                    webinar_id=webinar.id,
                    name=reg_data["name"],
                    email=reg_data["email"],
                )
                db.add(registration)

        db.commit()
        print(f"Seeded {len(WEBINARS)} webinars with registrations")

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
