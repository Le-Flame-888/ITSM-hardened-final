from django.contrib import admin
from .models import CustomUser, Permission, RolePermission


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ['email', 'nom', 'prenom', 'role', 'direction', 'is_active']
    list_filter = ['role', 'direction', 'is_active']
    search_fields = ['email', 'nom', 'prenom']
    readonly_fields = ['created_at']


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ['code', 'description', 'created_at']
    list_filter = ['code']
    search_fields = ['code', 'description']
    readonly_fields = ['created_at']


@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    list_display = ['role', 'permission', 'created_at']
    list_filter = ['role', 'permission']
    readonly_fields = ['created_at']
