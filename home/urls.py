from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    path('home',views.home_view,name='home'),
    path('',views.init_view,name='init')
]