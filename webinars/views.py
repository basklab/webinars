import csv
from datetime import date

from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.views.decorators.http import require_POST, require_http_methods

from .models import Webinar, Registration
from .forms import RegistrationForm, WebinarForm
from .utils import generate_ics, generate_google_calendar_url


# Public views

def webinar_list(request):
    """Homepage showing upcoming webinars."""
    today = date.today()
    webinars = Webinar.objects.filter(date__gte=today).order_by('date', 'time')
    return render(request, 'webinars/webinar_list.html', {'webinars': webinars})


def webinar_detail(request, pk):
    """Webinar detail page with registration form."""
    webinar = get_object_or_404(Webinar, pk=pk)
    form = RegistrationForm()
    return render(request, 'webinars/webinar_detail.html', {
        'webinar': webinar,
        'form': form,
    })


@require_POST
def register(request, pk):
    """Handle registration via HTMX."""
    webinar = get_object_or_404(Webinar, pk=pk)

    if webinar.is_past:
        return render(request, 'webinars/registration_form.html', {
            'webinar': webinar,
            'form': RegistrationForm(),
            'error': 'Вебинар уже прошёл',
        })

    if webinar.is_full:
        return render(request, 'webinars/registration_form.html', {
            'webinar': webinar,
            'form': RegistrationForm(),
            'error': 'Все места на вебинар заняты',
        })

    form = RegistrationForm(request.POST)
    if form.is_valid():
        registration = form.save(commit=False)
        registration.webinar = webinar
        registration.email = registration.email.lower()
        try:
            registration.save()
            return render(request, 'webinars/registration_success.html', {
                'webinar': webinar,
            })
        except IntegrityError:
            return render(request, 'webinars/registration_form.html', {
                'webinar': webinar,
                'form': form,
                'error': 'Этот email уже зарегистрирован на данный вебинар',
            })

    return render(request, 'webinars/registration_form.html', {
        'webinar': webinar,
        'form': form,
    })


def download_ics(request, pk):
    """Download ICS calendar file."""
    webinar = get_object_or_404(Webinar, pk=pk)
    ics_content = generate_ics(webinar)

    response = HttpResponse(ics_content, content_type='text/calendar; charset=utf-8')
    filename = webinar.title.replace(' ', '_')[:50]
    response['Content-Disposition'] = f'attachment; filename="{filename}.ics"'
    return response


def google_calendar_url(request, pk):
    """Redirect to Google Calendar."""
    webinar = get_object_or_404(Webinar, pk=pk)
    url = generate_google_calendar_url(webinar)
    return redirect(url)


# Admin views

def admin_login(request):
    """Custom admin login page."""
    if request.user.is_authenticated:
        return redirect('admin_dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.is_staff:
                login(request, user)
                return redirect('admin_dashboard')
            else:
                form.add_error(None, 'У вас нет прав доступа к панели администратора')
    else:
        form = AuthenticationForm()

    return render(request, 'webinars/admin/login.html', {
        'form': form,
        'debug': settings.DEBUG,
    })


def admin_logout(request):
    """Logout and redirect to homepage."""
    logout(request)
    return redirect('webinar_list')


@login_required
def admin_dashboard(request):
    """Admin dashboard listing all webinars."""
    webinars = Webinar.objects.all().order_by('-date', '-time')
    return render(request, 'webinars/admin/dashboard.html', {'webinars': webinars})


@login_required
def admin_webinar_create(request):
    """Create new webinar."""
    if request.method == 'POST':
        form = WebinarForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('admin_dashboard')
    else:
        form = WebinarForm()

    return render(request, 'webinars/admin/webinar_form.html', {
        'form': form,
        'title': 'Создать вебинар',
    })


@login_required
def admin_webinar_edit(request, pk):
    """Edit existing webinar."""
    webinar = get_object_or_404(Webinar, pk=pk)

    if request.method == 'POST':
        form = WebinarForm(request.POST, instance=webinar)
        if form.is_valid():
            form.save()
            return redirect('admin_dashboard')
    else:
        form = WebinarForm(instance=webinar)

    return render(request, 'webinars/admin/webinar_form.html', {
        'form': form,
        'webinar': webinar,
        'title': 'Редактировать вебинар',
    })


@login_required
@require_http_methods(['DELETE'])
def admin_webinar_delete(request, pk):
    """Delete webinar via HTMX."""
    webinar = get_object_or_404(Webinar, pk=pk)
    webinar.delete()
    return HttpResponse('')


@login_required
def admin_webinar_registrations(request, pk):
    """View webinar registrations."""
    webinar = get_object_or_404(Webinar, pk=pk)
    registrations = webinar.registrations.all().order_by('-created_at')
    return render(request, 'webinars/admin/webinar_registrations.html', {
        'webinar': webinar,
        'registrations': registrations,
    })


@login_required
def admin_export_csv(request, pk):
    """Export registrations as CSV."""
    webinar = get_object_or_404(Webinar, pk=pk)
    registrations = webinar.registrations.all().order_by('created_at')

    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="participants_{webinar.pk}.csv"'

    # Add BOM for Excel UTF-8 compatibility
    response.write('\ufeff')

    writer = csv.writer(response)
    writer.writerow(['#', 'Имя', 'Email', 'Дата регистрации'])

    for idx, reg in enumerate(registrations, 1):
        writer.writerow([
            idx,
            reg.name,
            reg.email,
            reg.created_at.strftime('%d.%m.%Y %H:%M'),
        ])

    return response
