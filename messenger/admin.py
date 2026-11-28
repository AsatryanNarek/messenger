from django.contrib import admin

from .models import Comment, Like, Post, Profile

admin.site.register([Post, Comment, Like, Profile])
