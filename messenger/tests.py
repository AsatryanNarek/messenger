from django.test import TestCase

# Create your tests here.
from django. test import TestCase
from .models import Post
from django.contrib.auth.models import User


class PostModelTest(TestCase):
    def setUp(self):
        User.objects.create(username="putiti19", password1="Narek1003.", password2="Narek1003.")
        user = User.objects.get(id=1)
        Post.objects.create(content="Hii19",link="google.com", author=user)