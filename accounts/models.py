from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    total_games = models.IntegerField(default=0)
    total_wins = models.IntegerField(default=0)
    best_score = models.IntegerField(default=0)
    total_points = models.IntegerField(default=0)
    bio = models.CharField(max_length=50)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    
    def __str__(self):
        return self.user.username
    
    @property
    def win_rate(self):
        if self.total_games == 0:
            return 0
        return round((self.total_wins / self.total_games) * 100, 2)
