from django.db import models

# Create your models here.

from django.contrib.auth.models import User


class Post(models.Model):
    content = models.TextField(blank=True, null=True)
    media = models.FileField(upload_to="posts_media/", blank=True, null=True)
    link = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')

    def __str__(self):
        return (self.content or "")[:50] or f"Публикация {self.pk}"
    @property
    def has_media_file(self):
        return bool(self.media and self.media.name and self.media.storage.exists(self.media.name))
    def __str__(self):
        return f"Профіль {self.user.username}"
    @property
    def has_avatar_file(self):
        return bool(self.avatar and self.avatar.name and self.avatar.storage.exists(self.avatar.name))



class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    media = models.FileField(
        upload_to="comments_media/", blank=True, null=True)

    def __str__(self):
        return self.content[:50]
    @property
    def has_media_file(self):
        return bool(self.media and self.media.name and self.media.storage.exists(self.media.name))


class Like(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='liked_posts')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('post', 'user')

class Profile(models.Model):
    avatar = models.ImageField(upload_to="avatar_media/", blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE)

class Chat(models.Model):
    first_user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="chats_as_first"
    )
    second_user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="chats_as_second"
    )
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["first_user", "second_user"],
                name="unique_chat_pair",
            ),
        ]

class Message(models.Model):
    chat = models.ForeignKey(
        Chat, on_delete=models.CASCADE, related_name="messages"
    )
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.CharField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)