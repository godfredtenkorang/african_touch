from django.urls import path
from . import views

urlpatterns = [
    path('', views.barber_dahsboard, name='barber_dashboard'),
]