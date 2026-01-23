from django.urls import path
from . import views

urlpatterns = [
    # Public URLs
    path('', views.webinar_list, name='webinar_list'),
    path('webinar/<int:pk>/', views.webinar_detail, name='webinar_detail'),
    path('webinar/<int:pk>/register/', views.register, name='register'),
    path('webinar/<int:pk>/calendar.ics', views.download_ics, name='download_ics'),
    path('webinar/<int:pk>/google-calendar/', views.google_calendar_url, name='google_calendar_url'),

    # Admin URLs
    path('admin/login/', views.admin_login, name='admin_login'),
    path('admin/logout/', views.admin_logout, name='admin_logout'),
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/webinars/new/', views.admin_webinar_create, name='admin_webinar_create'),
    path('admin/webinars/<int:pk>/edit/', views.admin_webinar_edit, name='admin_webinar_edit'),
    path('admin/webinars/<int:pk>/delete/', views.admin_webinar_delete, name='admin_webinar_delete'),
    path('admin/webinars/<int:pk>/', views.admin_webinar_registrations, name='admin_webinar_registrations'),
    path('admin/webinars/<int:pk>/export/', views.admin_export_csv, name='admin_export_csv'),
]
