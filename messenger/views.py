
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.db.models import Q

from .models import Chat, Message

User = get_user_model()


@login_required
def chat_list(request):
    chats = Chat.objects.filter(
        participants=request.user
    ).distinct().order_by("-updated_at")

    return render(request, "messenger/chat_list.html", {
        "chats": chats
    })


@login_required
def create_chat(request, user_id):
    other_user = get_object_or_404(User, id=user_id)

    if other_user == request.user:
        messages.error(request, "Не можна створити чат із собою.")
        return redirect("chat_list")

    existing_chat = Chat.objects.filter(
        participants=request.user
    ).filter(
        participants=other_user
    ).distinct()

    for chat in existing_chat:
        if chat.participants.count() == 2:
            return redirect("chat_detail", chat_id=chat.id)

    chat = Chat.objects.create()
    chat.participants.add(request.user, other_user)

    return redirect("chat_detail", chat_id=chat.id)


@login_required
def chat_detail(request, chat_id):
    chat = get_object_or_404(
        Chat,
        id=chat_id,
        participants=request.user
    )

    if request.method == "POST":
        content = request.POST.get("content", "").strip()

        if content:
            Message.objects.create(
                chat=chat,
                sender=request.user,
                content=content
            )
            chat.save()

        return redirect("chat_detail", chat_id=chat.id)

    chat_messages = chat.messages.select_related(
        "sender"
    ).all()

    chat_messages.filter(
        is_read=False
    ).exclude(
        sender=request.user
    ).update(is_read=True)

    other_users = chat.participants.exclude(
        id=request.user.id
    )

    return render(request, "messenger/chat_detail.html", {
        "chat": chat,
        "chat_messages": chat_messages,
        "other_users": other_users
    })


@login_required
def user_list(request):
    users = User.objects.exclude(
        id=request.user.id
    )

    return render(request, "messenger/user_list.html", {
        "users": users
    })
