from django.shortcuts import render, resolve_url,redirect,get_object_or_404
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import UserProfile
from django.db.models import Max
from .forms import UserProfileForm, UserForm
# Create your views here.

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method =='POST':
        email = request.POST['email']
        password = request.POST['pass']
        
        user = authenticate(request,username=email,password=password)
        if user is not None:
            login(request,user)
            return redirect('home')
        else:
            messages.error(request,'Failed to sign in. An error occurred.')
            return redirect('login')
    else:
        return render(request,'accounts/login.html')
def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method =='POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        if password !=confirm_password:
            messages.error(request,'Passwords do not match.')
            context = {'form_data': request.POST}
            return render(request, 'accounts/signup.html', context)
        try:
            if User.objects.filter(username=username).exists():
                messages.error(request, 'This username is already taken.')
                context = {'form_data': request.POST}
                return render(request, 'accounts/signup.html', context)

            if User.objects.filter(email=email).exists():
                messages.error(request, 'This email is already registered.')
                context = {'form_data': request.POST}
                return render(request, 'accounts/signup.html', context)
                
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )
            
            user.save()
            profile = UserProfile.objects.create(
                user = user,
            )
            profile.save()
            login(request, user,backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, 'Account created successfully! Welcome to Guess Master!')
            return redirect('home')

        except Exception as e:
            messages.error(request, f'An unexpected error occurred: {e}')
            context = {'form_data': request.POST}
            return render(request, 'accounts/signup.html', context)

    
        
    return render(request,'accounts/signup.html',{})
def logout_view(request):
    logout(request)
    return redirect('login')

def profile_view(request):
    user = request.user
    profile = get_object_or_404(UserProfile,user = user)
    # Compute best scores by difficulty
    from game.models import GameSession
    from game.achievements import get_user_achievements

    def best_score_for(difficulty):
        best = GameSession.objects.filter(user=user, is_won=True, difficulty=difficulty).aggregate(best_score=Max('score'))
        return best['best_score'] or 0

    best_by_difficulty = {
        'easy': best_score_for('easy'),
        'medium': best_score_for('medium'),
        'hard': best_score_for('hard'),
    }

    recent_achievements = list(get_user_achievements(user)[:3])

    context_dict={
        'user':user,
        'profile':profile,
        'best_by_difficulty': best_by_difficulty,
        'recent_achievements': recent_achievements,
    }
    return render(request,'accounts/user_profile.html',context_dict)


@login_required
def edit_profile(request):
    user = request.user
    profile = get_object_or_404(UserProfile, user=user)

    if request.method == 'POST':
        user_form = UserForm(request.POST, instance=user)
        profile_form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('user_profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        user_form = UserForm(instance=user)
        profile_form = UserProfileForm(instance=profile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'profile': profile,
    }
    return render(request, 'accounts/edit_profile.html', context)
