from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Booking, Service, Pricing


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['name', 'email', 'phone', 'date', 'time', 'message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4, 'class': 'form-control', 'placeholder': 'Any special requests or notes'}),
        }
        
    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if not phone:
            raise forms.ValidationError('Phone number is required.')
        return phone

# class BookingForm(forms.ModelForm):
#     """Booking form with dynamic service selection"""
    
#     class Meta:
#         model = Booking
#         fields = ['name', 'email', 'phone', 'staff', 'date', 'time', 'services', 'message']
#         widgets = {
#             'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
#             'time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
#             'message': forms.Textarea(attrs={'rows': 4, 'class': 'form-control', 'placeholder': 'Any special requests or notes'}),
#             'services': forms.SelectMultiple(attrs={'class': 'form-control', 'style': 'display:none;'}),
#         }
    
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.fields['name'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Your Full Name'})
#         self.fields['email'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Your Email Address'})
#         self.fields['phone'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Your Phone Number'})
#         self.fields['staff'].widget.attrs.update({'class': 'form-control'})
#         self.fields['services'].required = False
    
#     def clean_date(self):
#         date = self.cleaned_data.get('date')
#         if date and date < timezone.now().date():
#             raise ValidationError('You cannot book for a past date.')
#         return date
    
#     def clean(self):
#         cleaned_data = super().clean()
#         date = cleaned_data.get('date')
#         time = cleaned_data.get('time')
#         staff = cleaned_data.get('staff')
        
#         if date and time and staff:
#             # Check if slot is already booked
#             if Booking.objects.filter(
#                 date=date, 
#                 time=time, 
#                 staff=staff, 
#                 status__in=['pending', 'confirmed', 'in_progress']
#             ).exists():
#                 raise ValidationError('This time slot is already booked. Please choose another time.')
        
#         return cleaned_data

# class BookingStepForm(forms.Form):
#     """Multi-step booking form"""
#     # Step 1: Services
#     services = forms.MultipleChoiceField(
#         required=False,
#         widget=forms.CheckboxSelectMultiple(attrs={'class': 'service-checkbox'})
#     )
    
#     # Step 2: Staff, Date, Time
#     staff = forms.ChoiceField(choices=Booking.STAFF_CHOICES, widget=forms.RadioSelect)
#     date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}))
#     time = forms.ChoiceField(widget=forms.RadioSelect)
    
#     # Step 3: Customer Details
#     name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your Full Name'}))
#     email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Your Email Address'}))
#     phone = forms.CharField(max_length=20, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your Phone Number'}))
#     message = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 4, 'class': 'form-control', 'placeholder': 'Special requests'}))
    
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         # Populate services choices from database
#         services = Service.objects.filter(is_active=True)
#         service_choices = [(s.id, s.title) for s in services]
#         self.fields['services'].choices = service_choices
        
#         # Populate time choices
#         time_slots = self.generate_time_slots()
#         self.fields['time'].choices = [(t, t) for t in time_slots]
    
#     def generate_time_slots(self):
#         """Generate time slots from 8:00 AM to 8:00 PM"""
#         slots = []
#         current = timezone.datetime.strptime('8:00 AM', '%I:%M %p')
#         end = timezone.datetime.strptime('8:00 PM', '%I:%M %p')
        
#         while current <= end:
#             slots.append(current.strftime('%I:%M %p'))
#             current += timezone.timedelta(minutes=30)
        
#         return slots