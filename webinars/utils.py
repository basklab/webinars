from datetime import datetime, timedelta
from urllib.parse import urlencode


def generate_ics(webinar):
    """Generate ICS calendar file content for a webinar."""
    start_datetime = datetime.combine(webinar.date, webinar.time)
    end_datetime = start_datetime + timedelta(minutes=webinar.duration)

    def format_datetime(dt):
        return dt.strftime('%Y%m%dT%H%M%S')

    description = webinar.description.replace('\n', '\\n')
    if webinar.link:
        description += f'\\n\\nСсылка: {webinar.link}'

    lines = [
        'BEGIN:VCALENDAR',
        'VERSION:2.0',
        'PRODID:-//Webinar Schedule App//RU',
        'BEGIN:VEVENT',
        f'DTSTART:{format_datetime(start_datetime)}',
        f'DTEND:{format_datetime(end_datetime)}',
        f'SUMMARY:{webinar.title}',
        f'DESCRIPTION:{description}',
    ]

    if webinar.link:
        lines.append(f'URL:{webinar.link}')

    lines.extend([
        'END:VEVENT',
        'END:VCALENDAR',
    ])

    return '\r\n'.join(lines)


def generate_google_calendar_url(webinar):
    """Generate Google Calendar add event URL."""
    start_datetime = datetime.combine(webinar.date, webinar.time)
    end_datetime = start_datetime + timedelta(minutes=webinar.duration)

    def format_datetime(dt):
        return dt.strftime('%Y%m%dT%H%M%S')

    details = webinar.description
    if webinar.link:
        details += f'\n\nСсылка на вебинар: {webinar.link}'

    params = {
        'action': 'TEMPLATE',
        'text': webinar.title,
        'details': details,
        'dates': f'{format_datetime(start_datetime)}/{format_datetime(end_datetime)}',
    }

    return f'https://calendar.google.com/calendar/render?{urlencode(params)}'
