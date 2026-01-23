# Webinar Schedule App

Приложение для планирования вебинаров и сбора регистраций участников. Один администратор может создавать вебинары, пользователи могут регистрироваться на них.

## Возможности

- **Публичная часть**: список вебинаров, страница регистрации, добавление в календарь
- **Админ-панель**: создание/редактирование вебинаров, просмотр участников, экспорт в CSV
- **Лимит участников**: опциональное ограничение количества мест
- **Календарь**: кнопки "Добавить в Google Calendar" и скачивание .ics

## Технологии

- FastAPI (Python)
- HTMX
- SQLite + SQLAlchemy ORM
- Jinja2 Templates
- Tailwind CSS (CDN)

## Установка

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd webinar-schedule-app
```

### 2. Создание виртуального окружения

```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
# или
venv\Scripts\activate     # Windows
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Настройка переменных окружения

```bash
cp .env.example .env
```

Отредактируйте `.env` и установите пароль администратора:

```
ADMIN_PASSWORD=your_secure_password
SECRET_KEY=your-random-secret-key
```

### 5. (Опционально) Заполнение тестовыми данными

```bash
python seed.py
```

Создаст 4 вебинара и ~19 регистраций для демонстрации.

### 6. Запуск

```bash
uvicorn app.main:app --reload
```

Приложение будет доступно по адресу http://localhost:8000

## Использование

| URL | Описание |
|-----|----------|
| `/` | Список предстоящих вебинаров |
| `/webinar/:id` | Страница вебинара с формой регистрации |
| `/admin` | Админ-панель (требуется пароль) |
| `/admin/webinars/new` | Создание нового вебинара |

## Структура проекта

```
app/
├── main.py              # FastAPI приложение и роуты
├── models.py            # SQLAlchemy модели
├── database.py          # Подключение к БД
└── auth.py              # Аутентификация
templates/
├── base.html            # Базовый шаблон
├── index.html           # Главная (список вебинаров)
├── webinar_detail.html  # Страница вебинара
├── admin/               # Шаблоны админ-панели
└── partials/            # HTMX-фрагменты
static/                  # Статические файлы
seed.py                  # Заполнение тестовыми данными
```

## API Endpoints

### Публичные

- `GET /` - Список вебинаров
- `GET /webinar/{id}` - Страница вебинара
- `POST /register` - Регистрация на вебинар (HTMX)
- `GET /webinar/{id}/calendar.ics` - Скачать ICS файл

### Админ

- `GET /admin/login` - Страница входа
- `POST /admin/login` - Вход
- `GET /admin/logout` - Выход
- `GET /admin` - Дашборд
- `GET /admin/webinars/new` - Форма создания
- `POST /admin/webinars` - Создать вебинар
- `GET /admin/webinars/{id}` - Участники вебинара
- `GET /admin/webinars/{id}/edit` - Форма редактирования
- `POST /admin/webinars/{id}` - Обновить вебинар
- `DELETE /admin/webinars/{id}` - Удалить вебинар (HTMX)
- `GET /admin/webinars/{id}/export` - Экспорт CSV
