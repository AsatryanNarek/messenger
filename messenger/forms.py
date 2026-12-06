from django import forms

from .models import Comment, Post, Profile


class PostForm(forms.ModelForm):
    media = forms.ImageField(label="Фото", required=False)

    class Meta:
        model = Post
        fields = ["content", "media", "link"]
        labels = {"content": "Текст", "link": "Посилання"}

    def clean(self):
        data = super().clean()
        if not self.errors and not any(data.get(field) for field in self.Meta.fields):
            raise forms.ValidationError("Додайте текст, фото або посилання.")
        return data


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["content", "media"]
        labels = {"content": "Коментар", "media": "Фото"}


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["avatar", "bio"]
        labels = {"avatar": "Аватар", "bio": "Про себе"}
