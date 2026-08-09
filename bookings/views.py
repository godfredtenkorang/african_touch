from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
import json
from datetime import datetime, timedelta
from .models import *
from .forms import BookingForm
from django.core.exceptions import ValidationError
from accounts.models import Profile

# Create your views here.
def booking(request):
    barbers = Profile.objects.filter(is_barber=True).select_related('user')
    
    if request.method == 'POST':
        form = BookingForm(request.POST)
        services = request.POST.getlist('services')
        staff_id = request.POST.get('staff', '').strip()
        
        errors = {}
        if not services:
            errors['services'] = ['Please select at least one service.']
            
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
        
        if form.is_valid() and not errors:
            booking = form.save(commit=False)
            booking.services = ','.join(services)
            
            # Get the selected barber
            if staff_id:
                try:
                    profile = Profile.objects.get(id=staff_id, is_barber=True)
                    booking.staff = profile.user
                except Profile.DoesNotExist:
                    booking.staff = None
                
            booking.save()
            
          
            
            if is_ajax:
                return JsonResponse({'success': True})
            return render(request, 'bookings/book.html', {'form': BookingForm(), 'submitted': True, 'barbers': barbers})
        if form.errors:
            errors.update(form.errors)
        if is_ajax:
            print(errors)
            return JsonResponse({'success': False, 'errors': errors}, status=400)
        return render(request, 'bookings/book.html', {'form': form, 'errors': errors, 'submitted': False, 'barbers': barbers})
    
    form = BookingForm()
    return render(request, 'bookings/book.html', {'form': form, 'barbers': barbers})



def booking_confirmation(request, booking_id):
    """Booking confirmation page"""
    booking = get_object_or_404(Booking, id=booking_id)
    context = {
        'booking': booking,
        'services_list': booking.get_services_list(),
    }
    return render(request, 'bookings/booking_confirmation.html', context)