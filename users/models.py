
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import Q


class User(AbstractUser):
    ROLE_CHOICES = (
        ("user", "Користувач"),
        ("admin", "Адміністратор"),
    )

    email = models.EmailField(unique=True)

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="user"
    )

    avatar = models.ImageField(
        upload_to="avatars/",
        blank=True,
        null=True
    )

    cover = models.ImageField(
        upload_to="covers/",
        blank=True,
        null=True
    )

    bio = models.TextField(
        max_length=500,
        blank=True
    )

    following = models.ManyToManyField(
        "self",
        symmetrical=False,
        related_name="followers",
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.username

    def get_friends(self):
        accepted = FriendRequest.objects.filter(
            status="accepted"
        ).filter(
            Q(from_user=self) | Q(to_user=self)
        )

        friend_ids = set()

        for request in accepted:
            if request.from_user_id == self.pk:
                friend_ids.add(request.to_user_id)
            else:
                friend_ids.add(request.from_user_id)

        return User.objects.filter(pk__in=friend_ids)


class FriendRequest(models.Model):
    STATUS_CHOICES = (
        ("pending", "Очікує"),
        ("accepted", "Прийнято"),
        ("rejected", "Відхилено"),
    )

    from_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="sent_friend_requests"
    )

    to_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="received_friend_requests"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["from_user", "to_user"],
                name="unique_friend_request"
            )
        ]

    def __str__(self):
        return (
            f"{self.from_user.username} → "
            f"{self.to_user.username} ({self.status})"
        )
