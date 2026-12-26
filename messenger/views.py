from django.shortcuts import render

# Create your views here.
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic import CreateView
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm, ProfileForm
from .models import Chat, Like, Message, Post, Profile

class CustomLoginView(LoginView):
    template_name = "messenger/login.html"
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    next_page = "messenger:login"


class RegisterView(CreateView):
    template_name = "messenger/register.html"
    form_class = UserCreationForm

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        return redirect(settings.LOGIN_REDIRECT_URL)

def feed(request):
    posts = Post.objects.select_related("author").annotate(
        like_count=Count("likes", distinct=True),
        comment_count=Count("comments", distinct=True),
    ).order_by("-created_at", "-pk")
    liked_ids = []
    if request.user.is_authenticated:
        liked_ids = list(request.user.liked_posts.values_list("post_id", flat=True))
    return render(request, "messenger/feed.html", {"posts": posts, "liked_ids": liked_ids})


def post_detail(request, pk):
    post = get_object_or_404(Post.objects.select_related("author"), pk=pk)
    form = CommentForm()
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("messenger:login")
        form = CommentForm(request.POST, request.FILES)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            return redirect("messenger:detail", pk=pk)
    comments = post.comments.select_related("author").order_by("created_at")
    return render(request, "messenger/detail.html", {
        "post": post, "comments": comments, "form": form,
    })


@login_required
def post_create(request):
    form = PostForm()
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect("messenger:feed")
    return render(request, "messenger/form.html", {"form": form, "title": "Нова публікація"})


@login_required
def post_edit(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    form = PostForm(instance=post)
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect("messenger:detail", pk=pk)
    return render(request, "messenger/form.html", {"form": form, "title": "Редагувати публікацію"})


@login_required
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    if request.method == "POST":
        post.delete()
        return redirect("messenger:feed")
    return render(request, "messenger/form.html", {
        "title": "Видалити публікацію?", "button": "Видалити",
    })


@login_required
@require_POST
def post_like(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.POST.get("liked") == "1":
        Like.objects.get_or_create(post=post, user=request.user)
    else:
        Like.objects.filter(post=post, user=request.user).delete()
    return redirect(f"{reverse('messenger:feed')}#post-{pk}")


def profile(request, pk):
    member = get_object_or_404(User, pk=pk)
    return render(request, "messenger/profile.html", {
        "member": member,
        "profile": getattr(member, "profile", None),
        "posts": member.posts.select_related("author").order_by("-created_at"),
    })


@login_required
def profile_edit(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(instance=profile)
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect("messenger:profile", pk=request.user.pk)
    return render(request, "messenger/form.html", {"form": form, "title": "Редагувати профіль"})


@login_required
def inbox(request):
    chats = Chat.objects.filter(
        Q(first_user=request.user) | Q(second_user=request.user)
    ).select_related("first_user", "second_user").order_by("-pk")
    return render(request, "messenger/inbox.html", {"chats": chats})

@login_required
@require_POST
def chat_start(request):
    username = request.POST.get("username", "").strip()
    other_user = User.objects.filter(username=username, is_active=True).first()

    if other_user is None or other_user == request.user:
        chats = Chat.objects.filter(
            Q(first_user=request.user) | Q(second_user=request.user)
        ).select_related("first_user", "second_user").order_by("-pk")
        return render(request, "messenger/inbox.html", {
            "chats": chats,
            "error": "Вкажіть ім’я іншого зареєстрованого користувача.",
        })

    first_id, second_id = sorted([request.user.pk, other_user.pk])
    chat, _ = Chat.objects.get_or_create(
        first_user_id=first_id, second_user_id=second_id
    )
    return redirect("messenger:chat_detail", pk=chat.pk)

@login_required
def chat_detail(request, pk):
    chats = Chat.objects.filter(
        Q(first_user=request.user) | Q(second_user=request.user)
    ).select_related("first_user", "second_user")
    chat = get_object_or_404(chats, pk=pk)

    other_user = chat.first_user
    if chat.first_user == request.user:
        other_user = chat.second_user
    error = ""
    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        if 1 <= len(text) <= 2000:
            Message.objects.create(chat=chat, sender=request.user, text=text)
            return redirect("messenger:chat_detail", pk=chat.pk)
        error = "Введіть повідомлення від 1 до 2000 символів."

    return render(request, "messenger/chat.html", {
        "other_user": other_user,
        "chat_messages": chat.messages.select_related("sender").order_by(
            "created_at", "pk"
        ),
        "error": error,
    })