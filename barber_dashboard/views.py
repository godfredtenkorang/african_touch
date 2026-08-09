from django.shortcuts import render

# Create your views here.
def barber_dahsboard(request):
    return render(request, 'barber_dashboard/dashboard.html')