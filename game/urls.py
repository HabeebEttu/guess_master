from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    path('level_selection',views.level_selection_view,name='level'),
    path('play/<int:session_id>/', views.game_view, name='game_play'),
    path('api/guess/<int:session_id>/', views.process_game, name='process_guess_ajax')
    
]
