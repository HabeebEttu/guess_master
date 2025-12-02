"""
Achievement system for Guess Master.
Handles checking and awarding achievements to users.
"""
from django.db.models import Count, Q, Sum
from .models import Achievement, UserAchievement, GameSession
from accounts.models import UserProfile


def get_or_create_achievements():
    """Initialize default achievements in the database."""
    achievements_data = [
        # Win-based achievements
        {
            'name': 'First Win',
            'description': 'Win your first game',
            'icon': 'fas fa-trophy',
            'requirement': 'win_1',
            'achievement_type': 'win',
            'threshold': 1,
        },
        {
            'name': 'Winning Streak',
            'description': 'Win 5 games in a row',
            'icon': 'fas fa-fire',
            'requirement': 'streak_5',
            'achievement_type': 'streak',
            'threshold': 5,
        },
        {
            'name': 'Legendary Streak',
            'description': 'Win 10 games in a row',
            'icon': 'fas fa-crown',
            'requirement': 'streak_10',
            'achievement_type': 'streak',
            'threshold': 10,
        },
        # Difficulty achievements
        {
            'name': 'Easy Peasy',
            'description': 'Win an Easy game',
            'icon': 'fas fa-star',
            'requirement': 'win_easy_1',
            'achievement_type': 'difficulty',
            'threshold': 1,
        },
        {
            'name': 'Medium Master',
            'description': 'Win 5 Medium games',
            'icon': 'fas fa-star-half-alt',
            'requirement': 'win_medium_5',
            'achievement_type': 'difficulty',
            'threshold': 5,
        },
        {
            'name': 'Hard Mode Hero',
            'description': 'Win 5 Hard games',
            'icon': 'fas fa-certificate',
            'requirement': 'win_hard_5',
            'achievement_type': 'difficulty',
            'threshold': 5,
        },
        # Score achievements
        {
            'name': 'Century Club',
            'description': 'Score 500 total points',
            'icon': 'fas fa-coins',
            'requirement': 'points_500',
            'achievement_type': 'score',
            'threshold': 500,
        },
        {
            'name': 'Millionaire',
            'description': 'Score 5000 total points',
            'icon': 'fas fa-dollar-sign',
            'requirement': 'points_5000',
            'achievement_type': 'score',
            'threshold': 5000,
        },
        # Special achievements
        {
            'name': 'Perfect Game',
            'description': 'Win a Hard game in 1 attempt',
            'icon': 'fas fa-bolt',
            'requirement': 'perfect_hard',
            'achievement_type': 'special',
            'threshold': 1,
        },
        {
            'name': 'Quick Thinker',
            'description': 'Win 3 games with only 1 attempt',
            'icon': 'fas fa-rabbit',
            'requirement': 'one_attempt_wins_3',
            'achievement_type': 'special',
            'threshold': 3,
        },
    ]
    
    created_count = 0
    for data in achievements_data:
        achievement, created = Achievement.objects.get_or_create(
            requirement=data['requirement'],
            defaults={
                'name': data['name'],
                'description': data['description'],
                'icon': data['icon'],
                'achievement_type': data['achievement_type'],
                'threshold': data['threshold'],
            }
        )
        if created:
            created_count += 1
    
    return created_count


def award_achievement(user, requirement):
    """Award an achievement to a user if they don't already have it."""
    try:
        achievement = Achievement.objects.get(requirement=requirement)
        user_achievement, created = UserAchievement.objects.get_or_create(
            user=user,
            achievement=achievement
        )
        return created
    except Achievement.DoesNotExist:
        return False


def check_and_award_achievements(user):
    """
    Check all achievement conditions for a user and award any new achievements.
    Call this after a game is completed.
    """
    try:
        profile = UserProfile.objects.get(user=user)
    except UserProfile.DoesNotExist:
        return []
    
    awarded = []
    
    # 1. First Win
    if profile.total_wins >= 1 and award_achievement(user, 'win_1'):
        awarded.append('First Win')
    
    # 2. Win Streaks
    if profile.best_streak >= 5 and award_achievement(user, 'streak_5'):
        awarded.append('Winning Streak')
    if profile.best_streak >= 10 and award_achievement(user, 'streak_10'):
        awarded.append('Legendary Streak')
    
    # 3. Difficulty Wins
    easy_wins = GameSession.objects.filter(
        user=user, is_won=True, difficulty='easy'
    ).count()
    if easy_wins >= 1 and award_achievement(user, 'win_easy_1'):
        awarded.append('Easy Peasy')
    
    medium_wins = GameSession.objects.filter(
        user=user, is_won=True, difficulty='medium'
    ).count()
    if medium_wins >= 5 and award_achievement(user, 'win_medium_5'):
        awarded.append('Medium Master')
    
    hard_wins = GameSession.objects.filter(
        user=user, is_won=True, difficulty='hard'
    ).count()
    if hard_wins >= 5 and award_achievement(user, 'win_hard_5'):
        awarded.append('Hard Mode Hero')
    
    # 4. Score Achievements
    if profile.total_points >= 500 and award_achievement(user, 'points_500'):
        awarded.append('Century Club')
    if profile.total_points >= 5000 and award_achievement(user, 'points_5000'):
        awarded.append('Millionaire')
    
    # 5. Perfect Game (Hard difficulty, 1 attempt)
    perfect_games = GameSession.objects.filter(
        user=user, is_won=True, difficulty='hard', attempts=1
    ).count()
    if perfect_games >= 1 and award_achievement(user, 'perfect_hard'):
        awarded.append('Perfect Game')
    
    # 6. Quick Thinker (3 games won with 1 attempt each)
    one_attempt_wins = GameSession.objects.filter(
        user=user, is_won=True, attempts=1
    ).count()
    if one_attempt_wins >= 3 and award_achievement(user, 'one_attempt_wins_3'):
        awarded.append('Quick Thinker')
    
    return awarded


def get_user_achievements(user):
    """Get all achievements earned by a user with details."""
    return UserAchievement.objects.filter(user=user).select_related('achievement')


def get_achievement_progress(user):
    """Get progress towards achievements for a user (for UI display)."""
    try:
        profile = UserProfile.objects.get(user=user)
    except UserProfile.DoesNotExist:
        return {}
    
    easy_wins = GameSession.objects.filter(user=user, is_won=True, difficulty='easy').count()
    medium_wins = GameSession.objects.filter(user=user, is_won=True, difficulty='medium').count()
    hard_wins = GameSession.objects.filter(user=user, is_won=True, difficulty='hard').count()
    one_attempt_wins = GameSession.objects.filter(user=user, is_won=True, attempts=1).count()
    
    progress = {
        'first_win': {
            'current': profile.total_wins,
            'threshold': 1,
            'percentage': min(100, (profile.total_wins / 1) * 100) if profile.total_wins > 0 else 0,
        },
        'winning_streak': {
            'current': profile.best_streak,
            'threshold': 5,
            'percentage': min(100, (profile.best_streak / 5) * 100),
        },
        'legendary_streak': {
            'current': profile.best_streak,
            'threshold': 10,
            'percentage': min(100, (profile.best_streak / 10) * 100),
        },
        'easy_peasy': {
            'current': easy_wins,
            'threshold': 1,
            'percentage': min(100, (easy_wins / 1) * 100) if easy_wins > 0 else 0,
        },
        'medium_master': {
            'current': medium_wins,
            'threshold': 5,
            'percentage': min(100, (medium_wins / 5) * 100),
        },
        'hard_mode_hero': {
            'current': hard_wins,
            'threshold': 5,
            'percentage': min(100, (hard_wins / 5) * 100),
        },
        'century_club': {
            'current': profile.total_points,
            'threshold': 500,
            'percentage': min(100, (profile.total_points / 500) * 100),
        },
        'millionaire': {
            'current': profile.total_points,
            'threshold': 5000,
            'percentage': min(100, (profile.total_points / 5000) * 100),
        },
        'perfect_game': {
            'current': GameSession.objects.filter(
                user=user, is_won=True, difficulty='hard', attempts=1
            ).count(),
            'threshold': 1,
            'percentage': min(100, (GameSession.objects.filter(
                user=user, is_won=True, difficulty='hard', attempts=1
            ).count() / 1) * 100) if GameSession.objects.filter(
                user=user, is_won=True, difficulty='hard', attempts=1
            ).count() > 0 else 0,
        },
        'quick_thinker': {
            'current': one_attempt_wins,
            'threshold': 3,
            'percentage': min(100, (one_attempt_wins / 3) * 100),
        },
    }
    
    return progress
