from django.shortcuts import render, redirect
from .forms import *
from .models import *
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User, Group
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from datetime import datetime, timedelta
from django.views.decorators.csrf import csrf_exempt
import json

# Create your views here.
def login_view(request):
    """Login page with phone/email/username support role-based redirection."""
    if request.user.is_authenticated:
        # Redirect based on user role
        if request.user.groups.filter(name='Barber').exists():
            return redirect('barber_dashboard')  # Redirect to barber dashboard for staff users
        elif request.user.is_staff:
            return redirect('admin_dashboard')  # Redirect to admin dashboard for staff users
        else:
            return redirect('index')  # Redirect to home page for regular users
        
    if request.method == 'POST':
        form = PhoneAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            
            # Check if remember me is checked
            if not form.cleaned_data.get('remember_me'):
                request.session.set_expiry(0)  # Session expires on browser close
                
            # Check user role and redirect
            if user.groups.filter(name='Barber').exists():
                messages.success(request, f"Welcome {user.username}! You have successfully logged in as a Barber.")
                return redirect('barber_dashboard')  # Redirect to barber dashboard for staff users
            elif user.is_staff:
                messages.success(request, f"Welcome {user.username}! You have successfully logged in as an Admin.")
                return redirect('admin_dashboard')  # Redirect to admin dashboard for staff users
            else:
                messages.success(request, f"Welcome {user.username}! You have successfully logged in.")
                return redirect('index')  # Redirect to home page for regular users
        else:
            messages.error(request, "Invalid login credentials. Please try again.")
    else:
        form = PhoneAuthenticationForm()
    
    context = {
        'form': form,
        'title': 'Login'
    }

    return render(request, 'accounts/login.html', context)

def logout_view(request):
    """Logout user"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')

def register_view(request):
    """User registration view with phone number"""
    if request.user.is_authenticated:
        return redirect('index')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Add user to default group(Customer)
            customer_group, created = Group.objects.get_or_create(name='Customers')
            user.groups.add(customer_group)
            
            messages.success(request, "Account created successfully! You can now login.")
            return redirect('login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegistrationForm()
        
    return render(request, 'accounts/register.html', {'form': form})


# ============ CHECK USERNAME/EMAIL/PHONE AVAILABILITY ============

@csrf_exempt
def check_availability(request):
    """Check if username, email, or phone is available (AJAX)"""
    if request.method == 'POST':
        data = json.loads(request.body)
        field = data.get('field')
        value = data.get('value')
        
        if field == 'username':
            exists = User.objects.filter(username=value).exists()
        elif field == 'email':
            exists = User.objects.filter(email=value).exists()
        elif field == 'phone':
            exists = Profile.objects.filter(phone_number=value).exists()
        else:
            return JsonResponse({'error': 'Invalid field'}, status=400)
        
        return JsonResponse({'available': not exists})
    
    return JsonResponse({'error': 'Invalid request'}, status=400)