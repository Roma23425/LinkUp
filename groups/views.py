
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .models import (
    Group,
    GroupMembership,
    GroupPost,
    GroupMessage,
)


@login_required
def group_list(request):

    groups = Group.objects.annotate(
        total_members=Count(
            "memberships",
            filter=Q(memberships__status="member")
        )
    )

    memberships = {
        membership.group_id: membership
        for membership in GroupMembership.objects.filter(
            user=request.user
        )
    }

    # Додаємо статус користувача до кожної групи
    for group in groups:
        group.user_membership = memberships.get(group.id)

    return render(
        request,
        "groups/group_list.html",
        {
            "groups": groups,
            "memberships": memberships,
        }
    )


@login_required
def group_create(request):

    if request.method == "POST":

        name = request.POST.get("name", "").strip()
        description = request.POST.get("description", "").strip()
        privacy = request.POST.get("privacy", "public")

        if not name:
            messages.error(request, "Введи назву групи.")
            return redirect("group_create")

        if len(name) > 100:
            messages.error(request, "Назва занадто довга.")
            return redirect("group_create")

        if privacy not in ("public", "private"):
            privacy = "public"

        group = Group.objects.create(
            name=name,
            description=description,
            privacy=privacy,
            avatar=request.FILES.get("avatar"),
            cover=request.FILES.get("cover"),
            creator=request.user,
        )

        # Автор автоматично стає адміністратором

        GroupMembership.objects.create(
            group=group,
            user=request.user,
            status="member",
            role="admin",
        )

        messages.success(request, "Групу успішно створено!")

        return redirect("group_detail", group_id=group.id)

    return render(
        request,
        "groups/group_create.html"
    )


@login_required
def group_detail(request, group_id):

    group = get_object_or_404(
        Group,
        id=group_id
    )

    membership = GroupMembership.objects.filter(
        group=group,
        user=request.user
    ).first()

    is_member = bool(
        membership and membership.status == "member"
    )

    is_admin = bool(
        is_member and membership.role == "admin"
    )

    # Приватні групи доступні тільки учасникам
    if group.privacy == "private" and not is_member:

        messages.warning(
            request,
            "Це приватна група. Спочатку потрібно отримати доступ."
        )

        return redirect("group_list")

    posts = group.posts.select_related(
        "author"
    )

    chat_messages = []

    if is_member:

        chat_messages = group.messages.select_related(
            "sender"
        ).order_by("-created_at")[:100]

        chat_messages = list(reversed(chat_messages))

    pending_requests = []

    if is_admin:

        pending_requests = GroupMembership.objects.filter(
            group=group,
            status="pending"
        ).select_related("user")

    members = group.memberships.filter(
        status="member"
    ).select_related("user")

    return render(
        request,
        "groups/group_detail.html",
        {
            "group": group,
            "membership": membership,
            "is_member": is_member,
            "is_admin": is_admin,
            "posts": posts,
            "chat_messages": chat_messages,
            "pending_requests": pending_requests,
            "members": members,
        }
    )


@login_required
@require_POST
def group_join(request, group_id):

    group = get_object_or_404(
        Group,
        id=group_id
    )

    membership, created = GroupMembership.objects.get_or_create(
        group=group,
        user=request.user,
        defaults={
            "status": "member" if group.privacy == "public" else "pending",
            "role": "member",
        }
    )

    if not created:

        if membership.status == "pending":
            messages.info(
                request,
                "Твоя заявка вже очікує підтвердження."
            )

        elif membership.status == "member":
            messages.info(
                request,
                "Ти вже є учасником цієї групи."
            )

    elif group.privacy == "public":

        messages.success(
            request,
            "Ти приєднався до групи!"
        )

    else:

        messages.success(
            request,
            "Заявку на вступ надіслано адміністратору."
        )

    return redirect("group_detail", group_id=group.id)


@login_required
@require_POST
def group_leave(request, group_id):

    group = get_object_or_404(
        Group,
        id=group_id
    )

    membership = GroupMembership.objects.filter(
        group=group,
        user=request.user,
        status="member"
    ).first()

    if membership:

        if membership.role == "admin":

            other_admins = GroupMembership.objects.filter(
                group=group,
                role="admin",
                status="member"
            ).exclude(user=request.user)

            if not other_admins.exists():

                messages.error(
                    request,
                    "Спочатку признач іншого адміністратора."
                )

                return redirect(
                    "group_detail",
                    group_id=group.id
                )

        membership.delete()

        messages.success(
            request,
            "Ти покинув групу."
        )

    return redirect("group_list")


@login_required
@require_POST
def group_request_action(request, group_id, user_id):

    group = get_object_or_404(
        Group,
        id=group_id
    )

    is_admin = GroupMembership.objects.filter(
        group=group,
        user=request.user,
        status="member",
        role="admin"
    ).exists()

    if not is_admin:

        messages.error(
            request,
            "Недостатньо прав."
        )

        return redirect("group_list")

    membership = get_object_or_404(
        GroupMembership,
        group=group,
        user_id=user_id,
        status="pending"
    )

    action = request.POST.get("action")

    if action == "approve":

        membership.status = "member"

        membership.save(
            update_fields=["status"]
        )

        messages.success(
            request,
            f"{membership.user.username} тепер учасник групи."
        )

    elif action == "reject":

        membership.delete()

        messages.success(
            request,
            "Заявку відхилено."
        )

    return redirect(
        "group_detail",
        group_id=group.id
    )


@login_required
@require_POST
def group_post_create(request, group_id):

    group = get_object_or_404(
        Group,
        id=group_id
    )

    is_member = GroupMembership.objects.filter(
        group=group,
        user=request.user,
        status="member"
    ).exists()

    if not is_member:

        messages.error(
            request,
            "Тільки учасники можуть публікувати."
        )

        return redirect("group_list")

    text = request.POST.get("text", "").strip()
    image = request.FILES.get("image")

    if not text and not image:

        messages.error(
            request,
            "Додай текст або фотографію."
        )

        return redirect(
            "group_detail",
            group_id=group.id
        )

    GroupPost.objects.create(
        group=group,
        author=request.user,
        text=text,
        image=image,
    )

    messages.success(
        request,
        "Публікацію додано!"
    )

    return redirect(
        "group_detail",
        group_id=group.id
    )


@login_required
@require_POST
def group_message_send(request, group_id):

    group = get_object_or_404(
        Group,
        id=group_id
    )

    is_member = GroupMembership.objects.filter(
        group=group,
        user=request.user,
        status="member"
    ).exists()

    if not is_member:

        messages.error(
            request,
            "Тільки учасники можуть писати в чат."
        )

        return redirect("group_list")

    content = request.POST.get("content", "").strip()

    if content and len(content) <= 3000:

        GroupMessage.objects.create(
            group=group,
            sender=request.user,
            content=content,
        )

    return redirect(
        "group_detail",
        group_id=group.id
    )


@login_required
@require_POST
def group_member_remove(request, group_id, user_id):

    group = get_object_or_404(Group, id=group_id)

    is_admin = GroupMembership.objects.filter(
        group=group,
        user=request.user,
        status="member",
        role="admin"
    ).exists()

    if not is_admin:
        messages.error(request, "Недостатньо прав.")
        return redirect("group_detail", group_id=group.id)

    membership = get_object_or_404(
        GroupMembership,
        group=group,
        user_id=user_id,
        status="member"
    )

    if membership.user_id == group.creator_id:
        messages.error(request, "Не можна виключити творця групи.")
        return redirect("group_detail", group_id=group.id)

    if membership.role == "admin":
        messages.error(request, "Не можна виключити адміністратора.")
        return redirect("group_detail", group_id=group.id)

    username = membership.user.username
    membership.delete()

    messages.success(
        request,
        f"Користувача {username} виключено з групи."
    )

    return redirect("group_detail", group_id=group.id)
