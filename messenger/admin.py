from django.contrib import admin

from .models import Comment, Like, Post, Profile

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("id", "author", "created_at", "media")
    list_filter = ("created_at", "author")
    search_fields = ("content", "author__username", "link")
    readonly_fields = ("created_at",)
