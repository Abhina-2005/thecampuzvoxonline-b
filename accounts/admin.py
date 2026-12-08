from django.contrib import admin
from .models import AppUser, RefreshToken


@admin.register(AppUser)
class AppUserAdmin(admin.ModelAdmin):
    list_display = ("email", "name", "role", "status", "institution", "created_at")
    list_filter = ("role", "status")
    search_fields = ("email", "name")
    readonly_fields = ("id", "created_at")


@admin.register(RefreshToken)
class RefreshTokenAdmin(admin.ModelAdmin):
    list_display = ("jti", "user", "revoked", "expires_at")
    list_filter = ("revoked",)
    search_fields = ("user__email",)
