"""
URL patterns for tools app
"""

from django.urls import path
from . import views

app_name = 'tools'

urlpatterns = [
    path('list/', views.tools_list, name='tools_list'),
    path('convert/', views.upload_and_convert, name='upload_convert'),
    path('batch-convert/', views.batch_upload_and_convert, name='batch_convert'),
    path('status/<uuid:conversion_id>/', views.conversion_status, name='conversion_status'),
    path('download/<uuid:conversion_id>/', views.download_file, name='download_file'),
    path('history/', views.conversion_history, name='conversion_history'),
]
