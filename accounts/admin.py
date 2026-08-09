from django.contrib import admin
from .models import Profile
# Register your models here.

@admin.register(Profile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone_number', 'profile_picture')
    search_fields = ('user__username', 'user__email', 'phone_number')
    list_filter = ('user__is_staff', 'user__is_active')
    readonly_fields = ('created_at', 'updated_at')