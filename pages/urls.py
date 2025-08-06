# pages/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_page_view, name='home'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('signup/', views.signup_view, name='signup'),
    path('generate-idea/', views.generate_idea_view, name='generate_idea'), # ✨ Add this new URL
    path('annual-maintenance/', views.annual_maintenance_view, name='annual_maintenance'),
]
