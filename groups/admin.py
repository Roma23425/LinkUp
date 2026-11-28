
from django.contrib import admin

from .models import (
    Group,
    GroupMembership,
    GroupPost,
    GroupMessage,
)


class GroupMembershipInline(admin.TabularInline):
    model = GroupMembership
    extra = 0


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "creator",
        "privacy",
        "created_at",
    )

    list_filter = (
        "privacy",
        "created_at",
    )

    search_fields = (
        "name",
        "description",
        "creator__username",
    )

    inlines = [GroupMembershipInline]


@admin.register(GroupMembership)
class GroupMembershipAdmin(admin.ModelAdmin):

    list_display = (
        "group",
        "user",
        "status",
        "role",
        "joined_at",
    )

    list_filter = (
        "status",
        "role",
    )

    search_fields = (
        "group__name",
        "user__username",
    )


@admin.register(GroupPost)
class GroupPostAdmin(admin.ModelAdmin):

    list_display = (
        "group",
        "author",
        "created_at",
    )

    search_fields = (
        "group__name",
        "author__username",
        "text",
    )


@admin.register(GroupMessage)
class GroupMessageAdmin(admin.ModelAdmin):

    list_display = (
        "group",
        "sender",
        "created_at",
    )

    search_fields = (
        "group__name",
        "sender__username",
        "content",
    )
