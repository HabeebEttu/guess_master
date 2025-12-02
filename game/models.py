from django.db import models
from django.contrib.auth.models import User

class GameSession(models.Model):
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy (0-99)'),
        ('medium', 'Medium (0-999)'),
        ('hard', 'Hard (0-9999)'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES)
    target_number = models.IntegerField()
    attempts = models.IntegerField(default=0)
    max_attempts = models.IntegerField(default=10)
    is_won = models.BooleanField(default=False)
    score = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['is_won', '-score']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.difficulty} - {self.created_at}"

class GameAttempt(models.Model):
    session = models.ForeignKey(GameSession, on_delete=models.CASCADE, related_name='game_attempts')
    guess = models.IntegerField()
    hint = models.CharField(max_length=20)  # "too_high", "too_low", "correct"
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.session.user.username} - Guess: {self.guess}"

class Achievement(models.Model):
    ACHIEVEMENT_TYPES = [
        ('win', 'Win'),
        ('streak', 'Streak'),
        ('difficulty', 'Difficulty'),
        ('score', 'Score'),
        ('special', 'Special'),
    ]
    
    name = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=50)  # FontAwesome icon class
    requirement = models.CharField(max_length=100)
    achievement_type = models.CharField(max_length=20, choices=ACHIEVEMENT_TYPES, default='special')
    threshold = models.IntegerField(default=0)  # e.g., number of wins needed
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']

class UserAchievement(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='achievements')
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    earned_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'achievement']
        ordering = ['-earned_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.achievement.name}"