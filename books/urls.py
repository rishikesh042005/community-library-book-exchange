from django.urls import path

from . import views

app_name = "books"

urlpatterns = [
    path("", views.home, name="home"),
    path("books/", views.book_list, name="list"),
    path("books/new/", views.book_create, name="create"),
    path("books/<int:pk>/", views.book_detail, name="detail"),
    path("books/<int:pk>/edit/", views.book_update, name="update"),
    path("books/<int:pk>/delete/", views.book_delete, name="delete"),
    path("books/<int:pk>/request/", views.request_create, name="request_create"),
    path("requests/<int:pk>/<str:action>/", views.request_respond, name="request_respond"),
    path("dashboard/", views.dashboard, name="dashboard"),
]
