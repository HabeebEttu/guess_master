from django.shortcuts import render, resolve_url,redirect
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
# Create your views here.

def login_view(request):
    if request.method =='POST':
        email = request.POST['email']
        password = request.POST['pass']
        
        user = authenticate(request,username=email,password=password)
        if user is not None:
            messages.success(request,"Signed in successfully")
            login(request,user)
            return redirect('home')
        else:
            messages.error(request,'Failed to sign in An error occured ')
        return render(request,'accounts/login.html')
    else:
        return render(request,'accounts/login.html')
def register(request):
    return render(request,'accounts/signup.html',{})
def logout_view(request):
    logout(request)
    return redirect('login')