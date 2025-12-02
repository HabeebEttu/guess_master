from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    total_games = models.IntegerField(default=0)
    total_wins = models.IntegerField(default=0)
    best_score = models.IntegerField(default=0)
    total_points = models.IntegerField(default=0)
    bio = models.CharField(max_length=50,default = '')
    created_at = models.DateTimeField(auto_now_add = True)
    updated_at = models.DateTimeField(auto_now_add = True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    
    # Streak tracking
    current_streak = models.IntegerField(default=0)
    best_streak = models.IntegerField(default=0)
    last_game_won = models.BooleanField(default=False)
    
    def __str__(self):
        return self.user.username
    
    @property
    def win_rate(self):
        if self.total_games == 0:
            return 0
        return round((self.total_wins / self.total_games) * 100, 2)
    
    @property
    def streak_status(self):
        """Returns a friendly description of the current streak"""
        if self.current_streak == 0:
            return "No active streak"
        elif self.current_streak == 1:
            return f"🔥 {self.current_streak} win streak"
        else:
            return f"🔥 {self.current_streak} win streak"
