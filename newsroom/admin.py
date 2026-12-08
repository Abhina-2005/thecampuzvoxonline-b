from django.contrib import admin
from .models import AdSlot, Alert, Epaper, Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "series", "status", "is_epaper_eligible", "published_at")
    list_filter = ("status", "category", "is_epaper_eligible")
    search_fields = ("title", "slug", "summary")


admin.site.register(Epaper)
admin.site.register(AdSlot)
admin.site.register(Alert)
