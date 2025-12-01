from django.shortcuts import render, resolve_url,redirect
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
# Create your views here.

def login_view(request):
    if request.method =='POST':
        email = request.POST['email']
        password = request.POST['pass']
        
        user = authenticate(request,username=email,password=password)
        if user is not None:
            login(request,user)
            messages.success(request,"Signed in successfully")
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
