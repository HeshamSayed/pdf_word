"""
URL patterns for subscriptions
"""

from django.urls import path
from . import views

app_name = 'subscriptions'

urlpatterns = [
    path('plans/', views.subscription_plans, name='plans'),
    path('trial/', views.start_trial, name='start_trial'),
    path('checkout/', views.create_checkout_session, name='create_checkout'),
    path('cancel/', views.cancel_subscription, name='cancel_subscription'),
    path('webhook/', views.stripe_webhook, name='stripe_webhook'),
]
