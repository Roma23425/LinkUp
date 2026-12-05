from django.conf import settings
from django.db import models


class Group(models.Model):

    PRIVACY_CHOICES = (
        ("public", "Публічна"),
        ("private", "Приватна"),
    )

    name = models.CharField(max_length=100)

    description = models.TextField(
        max_length=2000,
        blank=True
    )

    avatar = models.ImageField(
        upload_to="groups/avatars/",
        blank=True,
        null=True
    )

    cover = models.ImageField(
        upload_to="groups/covers/",
        blank=True,
        null=True
    )

    privacy = models.CharField(
        max_length=10,
        choices=PRIVACY_CHOICES,
        default="public"
    )

    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="created_groups"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="GroupMembership",
        related_name="joined_groups"
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    @property
    def member_count(self):
        return self.memberships.filter(
            status="member"
        ).count()


class GroupMembership(models.Model):

    STATUS_CHOICES = (
        ("pending", "Очікує підтвердження"),
        ("member", "Учасник"),
    )

    ROLE_CHOICES = (
        ("admin", "Адміністратор"),
        ("member", "Учасник"),
    )

    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        related_name="memberships"
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="group_memberships"
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="member"
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default="member"
    )

    joined_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        unique_together = ("group", "user")
        ordering = ["joined_at"]

    def __str__(self):
        return f"{self.user} — {self.group}"


class GroupPost(models.Model):

    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        related_name="posts"
    )

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="group_posts"
    )

    text = models.TextField(blank=True)

    image = models.ImageField(
        upload_to="groups/posts/",
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.author} — {self.group}"


class GroupMessage(models.Model):

    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        related_name="messages"
    )

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="group_messages"
    )

    content = models.TextField(max_length=3000)

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.sender}: {self.content[:30]}"
