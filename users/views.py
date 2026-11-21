from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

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

    return render(
        request,
        "users/profile.html",
        {"profile_user": request.user}
    )


def public_profile(request, username):

    profile_user = get_object_or_404(
        User,
        username=username
    )

    return render(
        request,
        "users/profile.html",
        {"profile_user": profile_user}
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