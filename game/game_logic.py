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
    
def calculate_score(attempts, max_attempts, is_won):
    """Calculates the score based on remaining attempts."""
    if is_won:
        return max(0, 100 + (max_attempts - attempts) * 10)
    return 0