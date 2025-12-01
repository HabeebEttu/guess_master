from django.shortcuts import render, redirect, get_object_or_404
from .game_logic import generate_random_target_value, get_difficulty_range, check_guess, calculate_score
from .models import GameSession, GameAttempt
import random
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
import json
from django.utils import timezone
from django.http import JsonResponse
from datetime import datetime,timedelta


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
        session.score = calculate_score(session.attempts, session.max_attempts, is_won=True)
        is_game_over = True
    
    
    elif session.attempts >= session.max_attempts:
        session.is_won = False
        session.completed_at = timezone.now()
        session.score = 0
        is_game_over = True
    
    else:
        session.score = calculate_score(session.attempts, session.max_attempts, is_won=False)
    
    session.save()
    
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
    period = request.GET.get('period', 'all_time')
    now = timezone.now()
    if period == 'daily':
        start_date = now - timedelta(days=1)
    elif period == 'weekly':
        start_date = now - timedelta(days=7)
    else:  
        start_date = None
    queryset = GameSession.objects.filter(is_won=True)