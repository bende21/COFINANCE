from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'get_full_name', 'role', 'region', 'is_active')
    list_filter = ('role', 'region', 'is_active')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'telephone')
    fieldsets = UserAdmin.fieldsets + (
        ('Informations COFCI', {'fields': ('role', 'telephone', 'region', 'date_naissance')}),
    )
