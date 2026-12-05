from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("author", "title", "created_at")
    search_fields = ("author__username", "title", "text")
    list_filter = ("created_at",)
