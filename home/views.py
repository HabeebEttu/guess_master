from django.shortcuts import render,redirect
from accounts.models import UserProfile

# Create your views here.
def home_view(request):
    context = {}
    if request.user.is_authenticated:
        try:
            profile = UserProfile.objects.get(user=request.user)
            context['profile'] = profile
            context['streak_emoji'] = "🔥" if profile.current_streak > 0 else ""
        except UserProfile.DoesNotExist:
            profile = UserProfile.objects.create(user=request.user)
            context['profile'] = profile
    return render(request,'home/home.html', context)

def init_view(request):
    return redirect('home')