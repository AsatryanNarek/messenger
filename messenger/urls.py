from django.urls import path

from . import views

app_name = "messenger"

urlpatterns = [
    path("", views.feed, name="feed"),
    path("login/", views.CustomLoginView.as_view(), name="login"),
    path("logout/", views.CustomLogoutView.as_view(), name="logout"),
    path("register/", views.RegisterView.as_view(), name="register"),
    path("posts/new/", views.post_create, name="create"),
    path("posts/<int:pk>/", views.post_detail, name="detail"),
    path("posts/<int:pk>/edit/", views.post_edit, name="edit"),
    path("posts/<int:pk>/delete/", views.post_delete, name="delete"),
    path("posts/<int:pk>/like/", views.post_like, name="like"),
    path("profiles/<int:pk>/", views.profile, name="profile"),
    path("profiles/edit/", views.profile_edit, name="profile_edit"),
    path("messages/", views.inbox, name="inbox"),
    path("messages/start/", views.chat_start, name="chat_start"),
    path("messages/<int:pk>/", views.chat_detail, name="chat_detail"),
]
