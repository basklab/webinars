from django.contrib import admin
from django.utils.html import format_html
from .models import Webinar, Registration


class RegistrationInline(admin.TabularInline):
    model = Registration
    extra = 0
    readonly_fields = ['created_at']
    fields = ['name', 'email', 'created_at']


@admin.register(Webinar)
class WebinarAdmin(admin.ModelAdmin):
    list_display = ['title', 'date', 'time', 'duration', 'registration_info', 'status_badge']
    list_filter = ['date']
    search_fields = ['title', 'description']
    ordering = ['-date', '-time']
    inlines = [RegistrationInline]

    fieldsets = [
        (None, {
            'fields': ['title', 'description']
        }),
        ('Время и место', {
            'fields': ['date', 'time', 'duration', 'link']
        }),
        ('Участники', {
            'fields': ['max_participants']
        }),
    ]

    def registration_info(self, obj):
        count = obj.registration_count
        if obj.max_participants:
            return f'{count} / {obj.max_participants}'
        return str(count)
    registration_info.short_description = 'Регистрации'

    def status_badge(self, obj):
        status = obj.status
        colors = {
            'past': '#6b7280',
            'full': '#dc2626',
            'open': '#16a34a',
        }
        labels = {
            'past': 'Завершён',
            'full': 'Мест нет',
            'open': 'Открыта',
        }
        color = colors.get(status, '#6b7280')
        label = labels.get(status, status)
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; '
            'border-radius: 4px; font-size: 11px;">{}</span>',
            color, label
        )
    status_badge.short_description = 'Статус'


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'webinar', 'created_at']
    list_filter = ['webinar', 'created_at']
    search_fields = ['name', 'email', 'webinar__title']
    readonly_fields = ['created_at']
