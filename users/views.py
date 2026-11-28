
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib import messages

from .forms import RegisterForm, ProfileForm
from .models import User


def register(request):

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            return redirect("home")

    else:
        form = RegisterForm()

    return render(
        request,
        "users/register.html",
        {"form": form}
    )


@login_required
def profile(request):

    profile_user = request.user

    posts = profile_user.posts.select_related(
        "author"
    ).prefetch_related(
        "likes",
        "comments"
    )

    return render(
        request,
        "users/profile.html",
        {
            "profile_user": profile_user,
            "posts": posts,
            "is_following": False,
        }
    )


def public_profile(request, username):

    profile_user = get_object_or_404(
        User,
        username=username
    )

    posts = profile_user.posts.select_related(
        "author"
    ).prefetch_related(
        "likes",
        "comments"
    )

    is_following = False

    if request.user.is_authenticated:
        is_following = request.user.following.filter(
            pk=profile_user.pk
        ).exists()

    return render(
        request,
        "users/profile.html",
        {
            "profile_user": profile_user,
            "posts": posts,
            "is_following": is_following,
        }
    )


@login_required
@require_POST
def toggle_follow(request, username):

    profile_user = get_object_or_404(
        User,
        username=username
    )

    if request.user == profile_user:
        return redirect("profile")

    if request.user.following.filter(
        pk=profile_user.pk
    ).exists():

        request.user.following.remove(profile_user)

        messages.success(
            request,
            f"Ти відписався від {profile_user.username}"
        )

    else:

        request.user.following.add(profile_user)

        messages.success(
            request,
            f"Ти підписався на {profile_user.username}"
        )

    return redirect(
        "user_profile",
        username=profile_user.username
    )


@login_required
def edit_profile(request):

    if request.method == "POST":

        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=request.user
        )

        if form.is_valid():
            form.save()

            return redirect("profile")

    else:

        form = ProfileForm(
            instance=request.user
        )

    return render(
        request,
        "users/edit_profile.html",
        {"form": form}
    )
