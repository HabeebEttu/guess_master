import random 
from datetime import datetime


def get_difficulty_range(difficulty):
    if difficulty == 'easy':
        return 0,99
    elif difficulty == 'medium':
        return 0,999
    elif difficulty =='hard':
        return 0,9999
    else:
        return 0,99
    
def generate_random_target_value(difficulty):
    min_val, max_val = get_difficulty_range(difficulty)
    return random.randint(min_val,max_val)

def check_guess(target, guess):
    if guess == target:
        return "correct"
    elif guess > target:
        return "too_high"
    return "too_low"

def get_difficulty_multiplier(difficulty):
    """Returns score multiplier based on difficulty level."""
    multipliers = {
        'easy': 1.0,
        'medium': 2.0,
        'hard': 3.0,
    }
    return multipliers.get(difficulty, 1.0)
    
def calculate_score(attempts, max_attempts, difficulty='easy', is_won=False):
    """Calculates the score based on remaining attempts and difficulty.
    
    Score formula:
    - Easy: base 100 + (remaining attempts * 10)
    - Medium: base 200 + (remaining attempts * 20)
    - Hard: base 300 + (remaining attempts * 30)
    - Loss: 0 points
    
    Difficulty Multiplier:
    - Easy (0-99): 1x
    - Medium (0-999): 2x
    - Hard (0-9999): 3x
    """
    if not is_won:
        return 0
    
    remaining_attempts = max_attempts - attempts
    multiplier = get_difficulty_multiplier(difficulty)
    
    # Base score per difficulty
    base_scores = {
        'easy': 100,
        'medium': 200,
        'hard': 300,
    }
    base_score = base_scores.get(difficulty, 100)
    
    # Bonus: 10 points per remaining attempt, scaled by difficulty
    bonus = remaining_attempts * (10 * multiplier)
    
    total_score = int(base_score + bonus)
    return total_score

def get_score_by_difficulty(difficulty):
    """Returns score breakdown info for a given difficulty"""
    return {
        'easy': {'base': 100, 'multiplier': 1.0, 'range': '0-99', 'attempts': 7},
        'medium': {'base': 200, 'multiplier': 2.0, 'range': '0-999', 'attempts': 10},
        'hard': {'base': 300, 'multiplier': 3.0, 'range': '0-9999', 'attempts': 13},
    }.get(difficulty, {'base': 100, 'multiplier': 1.0, 'range': '0-99', 'attempts': 7})