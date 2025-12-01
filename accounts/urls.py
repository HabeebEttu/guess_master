from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    path('login_user',views.login_view,name='login'),
    path('logout_user',views.logout_view,name='logout'),
    path('register_user',views.register,name='signup')
]
