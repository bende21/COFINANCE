from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    path('',       views.liste_view, name='liste'),
    path('count/', views.count_view, name='count'),
]
