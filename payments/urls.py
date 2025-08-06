# payments/urls.py
from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('create-payment-intent/', views.create_payment_intent, name='create_payment_intent'),
    path('webhook/', views.stripe_webhook, name='stripe_webhook'),
    path('subscribe/', views.subscribe_view, name='subscribe'),
    path('manage-subscription/', views.manage_subscription_view, name='manage_subscription'),
]