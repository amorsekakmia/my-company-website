# pages/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_page_view, name='home'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('signup/', views.signup_view, name='signup'),
    path('generate-idea/', views.generate_idea_view, name='generate_idea'),
    path('annual-maintenance/', views.annual_maintenance_view, name='annual_maintenance'),
    path('consultation-booking/', views.consultation_booking_view, name='consultation_booking'),
    
    # API endpoints
    path('api/services/', views.api_services, name='api_services'),
    path('api/testimonials/', views.api_testimonials, name='api_testimonials'),
    path('api/projects/', views.api_projects, name='api_projects'),
    path('api/team/', views.api_team, name='api_team'),
    path('api/faqs/', views.api_faqs, name='api_faqs'),
    path('api/contact/', views.api_contact_submit, name='api_contact'),
]
