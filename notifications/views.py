
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST

from .models import Notification


@login_required
def notification_list(request):
    notifications = (
        Notification.objects
        .filter(recipient=request.user)
        .select_related("sender", "post")
    )

    return render(request, "notifications/list.html", {
        "notifications": notifications,
    })


@login_required
@require_POST
def mark_all_read(request):
    Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).update(is_read=True)

    return redirect("notification_list")


@login_required
def notification_open(request, pk):
    notification = get_object_or_404(
        Notification,
        pk=pk,
        recipient=request.user
    )

    notification.is_read = True
    notification.save(update_fields=["is_read"])

    if notification.post_id:
        return redirect("post_detail", pk=notification.post_id)

    return redirect(
        "user_profile",
        username=notification.sender.username
    )
