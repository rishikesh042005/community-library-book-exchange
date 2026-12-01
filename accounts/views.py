from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ProfileUpdateForm, SignUpForm, UserUpdateForm
from .models import Profile


def signup(request):
    if request.user.is_authenticated:
        return redirect("books:list")
    form = SignUpForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.first_name}! Your account is ready.")
        return redirect("books:list")
    return render(request, "accounts/signup.html", {"form": form})


@login_required
def profile(request):
    from books.models import Book

    profile_obj, _ = Profile.objects.get_or_create(user=request.user)
    my_books = Book.objects.filter(owner=request.user)
    return render(
        request,
        "accounts/profile.html",
        {"profile": profile_obj, "book_count": my_books.count(), "recent_books": my_books[:5]},
    )


@login_required
def profile_edit(request):
    profile_obj, _ = Profile.objects.get_or_create(user=request.user)
    user_form = UserUpdateForm(request.POST or None, instance=request.user)
    profile_form = ProfileUpdateForm(request.POST or None, request.FILES or None, instance=profile_obj)
    if request.method == "POST" and user_form.is_valid() and profile_form.is_valid():
        user_form.save()
        profile_form.save()
        messages.success(request, "Profile updated.")
        return redirect("accounts:profile")
    return render(
        request,
        "accounts/profile_edit.html",
        {"user_form": user_form, "profile_form": profile_form, "profile": profile_obj},
    )
