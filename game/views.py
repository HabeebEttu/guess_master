from django.shortcuts import render, redirect, get_object_or_404
from .game_logic import generate_random_target_value, get_difficulty_range, check_guess, calculate_score
from .models import GameSession, GameAttempt, Achievement
from .achievements import check_and_award_achievements, get_user_achievements, get_achievement_progress
import random
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
import json
from django.utils import timezone
from django.http import JsonResponse
from datetime import datetime,timedelta
from django.db.models import Sum,Count,Avg,Q,Max
from accounts.models import UserProfile

@login_required()
def level_selection_view(request):
    if request.method == 'POST':
        level = request.POST.get('level')
        if level not in ['easy', 'medium', 'hard']:
            return redirect('home')
        
        target = generate_random_target_value(level)
        max_attempts_map = {
            'easy': 7,
            'medium': 10,
            'hard': 13
        }
        max_attempts = max_attempts_map.get(level, 10)
        
        # Create new game session
        session = GameSession.objects.create(
            user=request.user,
            difficulty=level,
            target_number=target,
            max_attempts=max_attempts,
        )
        
        
        return redirect('game_play', session_id=session.id)
    
    # GET request - just show level selection (no session needed)
    return render(request, 'game/level-selection.html', {})


@login_required
def game_view(request, session_id):
    """Active game view - requires session object"""
    session = get_object_or_404(GameSession, id=session_id, user=request.user)
    
    # Check if game is already over
    if session.is_won or session.attempts >= session.max_attempts:
        game_over = True
        correct_number = session.target_number
    else:
        game_over = False
        correct_number = None
    
    min_val, max_val = get_difficulty_range(session.difficulty)
    attempts = session.game_attempts.all().order_by('-created_at')  # Most recent first
    
    # Calculate current stats
    attempts_left = session.max_attempts - session.attempts
    attempts_made = session.attempts
    progress_percentage = (attempts_made / session.max_attempts) * 100 if session.max_attempts > 0 else 0
    
    context = {
        'session': session,
        'min_val': min_val,
        'max_val': max_val,
        'attempts': attempts,
        'game_over': game_over,
        'correct_number': correct_number,
        'difficulty': session.difficulty,
        'attempts_left': attempts_left,
        'attempts_made': attempts_made,
        'total_attempts': session.max_attempts,
        'current_score': session.score,
        'progress_percentage': progress_percentage,
    }
    
    return render(request, 'game/game-play.html', context)

def update_profile_stats(user):
    """
    Update user profile statistics including streak tracking
    Call this after completing a game
    """
    profile, created = UserProfile.objects.get_or_create(user=user)
    
    completed_games = GameSession.objects.filter(
        user=user,
        completed_at__isnull=False
    )
    
    profile.total_games = completed_games.count()
    profile.total_wins = completed_games.filter(is_won=True).count()
    profile.total_points = completed_games.aggregate(
        total=Sum('score')
    )['total'] or 0
    profile.best_score = completed_games.aggregate(
        best=Max('score')
    )['best'] or 0
    profile.updated_at = datetime.now()
    
    # Update streak
    last_game = completed_games.order_by('-completed_at').first()
    if last_game:
        if last_game.is_won:
            # Game was won - increment streak
            if profile.last_game_won:
                profile.current_streak += 1
            else:
                profile.current_streak = 1
            profile.last_game_won = True
            
            # Update best streak if current exceeds it
            if profile.current_streak > profile.best_streak:
                profile.best_streak = profile.current_streak
        else:
            # Game was lost - reset streak
            profile.last_game_won = False
            profile.current_streak = 0
    
    profile.save()
    return profile


@login_required
@require_POST
def process_game(request, session_id):
    """Process AJAX guess submission"""
    session = get_object_or_404(GameSession, id=session_id, user=request.user)
    
    if session.is_won or session.attempts >= session.max_attempts:
        return JsonResponse({'error': 'Game already completed.'}, status=400)
    
    try:
        data = json.loads(request.body)
        guess_value = int(data.get('guess'))
    except (ValueError, TypeError, json.JSONDecodeError):
        return JsonResponse({'error': 'Invalid guess provided.'}, status=400)
    
    min_val, max_val = get_difficulty_range(session.difficulty)
    if not (min_val <= guess_value <= max_val):
        return JsonResponse({
            'error': f'Guess must be between {min_val} and {max_val}.'
        }, status=400)
    
    hint = check_guess(session.target_number, guess_value)
    session.attempts += 1
    is_game_over = False
    
    if hint == 'correct':
        session.is_won = True
        session.completed_at = timezone.now()
        session.score = calculate_score(session.attempts, session.max_attempts, session.difficulty, is_won=True)
        is_game_over = True
    
    
    elif session.attempts >= session.max_attempts:
        session.is_won = False
        session.completed_at = timezone.now()
        session.score = 0
        is_game_over = True
    
    else:
        session.score = calculate_score(session.attempts, session.max_attempts, session.difficulty, is_won=False)
    
    session.save()
    if is_game_over:
        update_profile_stats(request.user)
        # Check and award achievements
        newly_awarded = check_and_award_achievements(request.user)
        if newly_awarded:
            response_data['newly_awarded_achievements'] = newly_awarded

    GameAttempt.objects.create(
        session=session,
        guess=guess_value,
        hint=hint
    )
    
    # Prepare response
    response_data = {
        'guess': guess_value,
        'hint': hint,
        'attempts_left': session.max_attempts - session.attempts,
        'attempts_made': session.attempts,
        'total_attempts': session.max_attempts,
        'is_game_over': is_game_over,
        'is_won': session.is_won,
        'score': session.score,
        'correct_number': session.target_number if is_game_over else None
    }
    
    return JsonResponse(response_data)

@login_required
def leaderboard_view(request):
    return render(request, 'game/leaderboard.html')


@login_required
def leaderboard_data_api(request):
    """API endpoint that returns leaderboard data as JSON"""
    
    period = request.GET.get('period', 'all_time')
    now = timezone.now()
    if period == 'daily':
        start_date = now - timedelta(days=1)
    elif period == 'weekly':
        start_date = now - timedelta(days=7)
    else:
        start_date = None
    
    queryset = GameSession.objects.filter( completed_at__isnull=False)
    
    if start_date:
        queryset = queryset.filter(completed_at__gte=start_date)
    
    leaderboard_data = (
        queryset
        .values('user__id', 'user__username', 'user__first_name', 'user__last_name')
        .annotate(
            total_score=Sum('score'),
            total_games=Count('id'),
            total_wins=Count('id', filter=Q(is_won=True)),
            avg_score=Avg('score')
        )
        .order_by('-total_score', '-total_wins', 'user__username')[:10] 
    )
    
    # Color palette for avatars
    colors = ['#3b82f6', '#8b5cf6', '#ec4899', '#f59e0b', '#10b981', '#6366f1', '#ef4444', '#14b8a6']
    
    leaderboard = []
    for rank, entry in enumerate(leaderboard_data, start=1):
        # Get user info
        username = entry['user__username']
        first_name = entry['user__first_name'] or ''
        last_name = entry['user__last_name'] or ''
        
        # Generate display name and initials
        if first_name and last_name:
            initials = f"{first_name[0]}{last_name[0]}".upper()
            display_name = f"{first_name} {last_name}"
        elif first_name:
            initials = first_name[:2].upper()
            display_name = first_name
        else:
            initials = username[:2].upper()
            display_name = username
        
        win_rate = (entry['total_wins'] / entry['total_games'] * 100) if entry['total_games'] > 0 else 0
        
        # Assign color based on rank
        color = colors[(rank - 1) % len(colors)]
        
        leaderboard.append({
            'rank': rank,
            'user_id': entry['user__id'],
            'username': username,
            'display_name': display_name,
            'initials': initials,
            'total_score': entry['total_score'],
            'total_games': entry['total_games'],
            'total_wins': entry['total_wins'],
            'avg_score': round(entry['avg_score'], 1) if entry['avg_score'] else 0,
            'win_rate': round(win_rate,1),
            'color': color,
            'is_current_user': entry['user__id'] == request.user.id
        })
    

    current_user_rank = None
    current_user_stats = None
    
    if request.user.is_authenticated:
        current_user_in_top = any(entry['is_current_user'] for entry in leaderboard)
        
        if not current_user_in_top:
            user_queryset = queryset.filter(user=request.user)
            user_stats = user_queryset.aggregate(
                total_score=Sum('score'),
                total_games=Count('id'),
                total_wins=Count('id', filter=Q(is_won=True))
            )
            
            user_score = user_stats['total_score'] or 0
            
            if user_score > 0:
                higher_scores = (
                    queryset
                    .values('user__id')
                    .annotate(total_score=Sum('score'))
                    .filter(total_score__gt=user_score)
                    .count()
                )
                
                current_user_rank = higher_scores + 1
                current_user_stats = {
                    'total_score': user_score,
                    'total_games': user_stats['total_games'],
                    'total_wins': user_stats['total_wins']
                }
    
    response_data = {
        'leaderboard': leaderboard,
        'period': period,
        'current_user_rank': current_user_rank,
        'current_user_stats': current_user_stats,
        'total_players': len(leaderboard),
        'current_user_id': request.user.id
    }
    
    return JsonResponse(response_data)

@login_required
def achievements_view(request):
    """Display user achievements and progress"""
    earned_achievements = get_user_achievements(request.user)
    progress = get_achievement_progress(request.user)
    
    # Get all achievements for comparison
    all_achievements = Achievement.objects.all().order_by('achievement_type', 'name')
    earned_ids = set(ua.achievement_id for ua in earned_achievements)
    
    achievements_data = []
    for achievement in all_achievements:
        is_earned = achievement.id in earned_ids
        earned_obj = next((ua for ua in earned_achievements if ua.achievement_id == achievement.id), None)
        
        achievements_data.append({
            'achievement': achievement,
            'is_earned': is_earned,
            'earned_at': earned_obj.earned_at if earned_obj else None,
        })
    
    context = {
        'achievements': achievements_data,
        'progress': progress,
        'total_achievements': len(all_achievements),
        'earned_count': len(earned_achievements),
    }
    
    return render(request, 'game/achievements.html', context)
