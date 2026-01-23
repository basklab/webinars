# Webinar Schedule App

Приложение для планирования вебинаров и сбора регистраций участников. Один администратор может создавать вебинары, пользователи могут регистрироваться на них.

## Возможности

- **Публичная часть**: список вебинаров, страница регистрации, добавление в календарь
- **Админ-панель**: создание/редактирование вебинаров, просмотр участников, экспорт в CSV
- **Лимит участников**: опциональное ограничение количества мест
- **Календарь**: кнопки "Добавить в Google Calendar" и скачивание .ics
- **HTMX**: интерактивная регистрация без перезагрузки страницы

## Технологии

- Django 4.2 LTS
- HTMX 1.9
- Tailwind CSS (via CDN)
- SQLite (dev) / PostgreSQL (prod)
- pytest для тестирования

## Установка

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd webinar-schedule-django-htmx
```

### 2. Создание виртуального окружения и установка зависимостей

```bash
uv venv
uv pip install -r requirements.txt
```

Или с pip:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Настройка переменных окружения

```bash
cp .env.example .env
```

Отредактируйте `.env`:

```bash
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

Для генерации SECRET_KEY:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(50))"
```

### 4. Применение миграций

```bash
source .venv/bin/activate
python manage.py migrate
```

### 5. (Опционально) Заполнение тестовыми данными

```bash
python manage.py seed_data
```

Создаст:
- Тестового администратора: `admin` / `admin`
- 4 вебинара и ~19 регистраций для демонстрации

### 6. Запуск

```bash
python manage.py runserver
```

Приложение будет доступно по адресу http://localhost:8000

## Использование

| URL | Описание |
|-----|----------|
| `/` | Список предстоящих вебинаров |
| `/webinar/<id>/` | Страница вебинара с формой регистрации |
| `/admin/` | Кастомная админ-панель |
| `/admin/webinars/new/` | Создание нового вебинара |
| `/django-admin/` | Стандартная Django Admin |

## Команды

| Команда | Описание |
|---------|----------|
| `python manage.py runserver` | Запуск dev-сервера |
| `python manage.py migrate` | Применить миграции |
| `python manage.py seed_data` | Заполнить тестовыми данными |
| `python manage.py createsuperuser` | Создать администратора |
| `pytest` | Запуск тестов |
| `pytest --cov=webinars` | Тесты с покрытием кода |

## Структура проекта

```
webinar-schedule-django-htmx/
├── webinar_project/          # Конфигурация Django
│   ├── settings.py           # Настройки (использует django-environ)
│   ├── urls.py               # Корневые URL
│   └── wsgi.py               # WSGI приложение
├── webinars/                 # Основное приложение
│   ├── models.py             # Модели Webinar, Registration
│   ├── views.py              # Контроллеры
│   ├── forms.py              # Формы Django
│   ├── urls.py               # URL приложения
│   ├── admin.py              # Настройка Django Admin
│   ├── tests.py              # Тесты (pytest)
│   ├── utils.py              # Генерация ICS, Google Calendar URL
│   ├── management/commands/  # Кастомные команды
│   └── templates/            # Шаблоны
├── requirements.txt          # Зависимости Python
├── pytest.ini                # Конфигурация pytest
├── .env.example              # Пример переменных окружения
└── .env                      # Переменные окружения (не в git)
```

## Безопасность

- Секреты хранятся в переменных окружения (django-environ)
- В production автоматически включаются:
  - HTTPS redirect
  - Secure cookies
  - HSTS headers
  - CSP headers
- CSRF защита включена
- Пароли валидируются стандартными Django validators

## Production

Для деплоя:

1. Установите `DEBUG=False` в `.env`
2. Добавьте домен в `ALLOWED_HOSTS`
3. Используйте PostgreSQL вместо SQLite
4. Запускайте через gunicorn:

```bash
gunicorn webinar_project.wsgi:application
```
