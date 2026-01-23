from django.db import models
from django.utils import timezone
from datetime import datetime


class Webinar(models.Model):
    title = models.CharField('Название', max_length=255)
    description = models.TextField('Описание')
    date = models.DateField('Дата')
    time = models.TimeField('Время')
    duration = models.PositiveIntegerField('Длительность (мин)')
    max_participants = models.PositiveIntegerField('Макс. участников', null=True, blank=True)
    link = models.URLField('Ссылка', max_length=500, blank=True)
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Вебинар'
        verbose_name_plural = 'Вебинары'
        ordering = ['date', 'time']

    def __str__(self):
        return self.title

    @property
    def registration_count(self):
        return self.registrations.count()

    @property
    def is_full(self):
        if self.max_participants is None:
            return False
        return self.registration_count >= self.max_participants

    @property
    def is_past(self):
        webinar_datetime = datetime.combine(self.date, self.time)
        now = timezone.now().replace(tzinfo=None)
        return webinar_datetime < now

    @property
    def available_spots(self):
        if self.max_participants is None:
            return None
        return max(0, self.max_participants - self.registration_count)

    @property
    def status(self):
        if self.is_past:
            return 'past'
        if self.is_full:
            return 'full'
        return 'open'

    @property
    def status_display(self):
        status_map = {
            'past': 'Завершён',
            'full': 'Мест нет',
            'open': 'Открыта регистрация',
        }
        return status_map.get(self.status, '')


class Registration(models.Model):
    webinar = models.ForeignKey(
        Webinar,
        on_delete=models.CASCADE,
        related_name='registrations',
        verbose_name='Вебинар'
    )
    name = models.CharField('Имя', max_length=255)
    email = models.EmailField('Email')
    created_at = models.DateTimeField('Дата регистрации', auto_now_add=True)

    class Meta:
        verbose_name = 'Регистрация'
        verbose_name_plural = 'Регистрации'
        unique_together = ['webinar', 'email']
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} - {self.webinar.title}'
