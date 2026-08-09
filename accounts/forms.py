from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from .models import *


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter your email'}))
    phone_number = forms.CharField(required=False, widget=forms.TextInput(attrs={'class':'form-control', 'plasceholder':'Enter your phone number'}))
    first_name = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First name'}))
    last_name = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last name'}))
    
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone_number', 'password1', 'password2']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget = forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter password'})
        self.fields['password2'].widget = forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm password'})
        self.fields['username'].widget = forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Choose a username'})

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Email already registered.')
        return email
    
    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number')
        if phone:
            # Check if phone number already exists
            if Profile.objects.filter(phone_number=phone).exists():
                raise forms.ValidationError('Phone number already registered.')
        return phone
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data.get('first_name', '')
        user.last_name = self.cleaned_data.get('last_name', '')
        
        if commit:
            user.save()
            # Update profile with phone number
            profile = user.profile
            profile.phone_number = self.cleaned_data.get('phone_number', '')
            profile.save()
        
        return user

class PhoneAuthenticationForm(AuthenticationForm):
    """Custom authentication form that accepts username, email, or phone number for login."""
    username = forms.CharField(
        label='Username / Email / Phone Number', max_length=254,
        widget=forms.TextInput(attrs={
            'class': 'form-control', 
            'placeholder': 'Username, Email, or Phone Number'
        })
        )
    
    password = forms.CharField(
        label='Password',
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control', 
            'placeholder': 'Enter Your Password'
        }),
    )
    remember_me = forms.BooleanField(
        required=False, 
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        }),
        label='Remember Me'
    )

    def clean(self):
        username = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password')

        if username and password:
            # Try to authenticate using the provided username/email/phone number
            user = None
            
            # Check if the username is a phone number (simple check for digits)
            if username.isdigit() or (username.startswith('+') and username[1:].isdigit()):
                try:
                    profile = Profile.objects.get(phone_number=username)
                    user = profile.user
                except Profile.DoesNotExist:
                    pass
                
            # If not found by phone number, try username
            if not user:
                try:
                    # Try username
                    user = User.objects.get(username=username)
                except User.DoesNotExist:
                    try:
                        # Try email
                        user = User.objects.get(email=username)
                    except User.DoesNotExist:
                        pass
            
            if not user:
                raise forms.ValidationError(
                    "Invalid username/email/phone number or password.",
                    code='invalid_login',
                )
                
            # Authenticate with the found user
            authenticated_user = authenticate(username=user.username, password=password)
            if authenticated_user is None:
                raise forms.ValidationError(
                    "Invalid username/email/phone number or password.",
                    code='invalid_login',
                )
            self.user_cache = authenticated_user
            
        else:
            raise forms.ValidationError(
                "Please enter both username/email/phone number and password.",
                code='invalid_login',
            )

        return self.cleaned_data
    
    def get_user(self):
        return self.user_cache

class UserLoginForm(forms.Form):
    """Alternative login form for AJAX or custom login"""
    
    identifier = forms.CharField(
        max_length=254,
        widget=forms.TextInput(attrs={
            'autofocus': True, 
            'class': 'form-control', 
            'placeholder': 'Username, Email, or Phone Number'
        })
    )
    
    password = forms.CharField(
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control', 
            'placeholder': 'Enter Your Password'
        }),
    )
    remember_me = forms.BooleanField(
        required=False, 
    )