
from django.db.models.signals import post_save, m2m_changed
from django.dispatch import receiver

from users.models import User, FriendRequest
from posts.models import Post, Like, Comment
from .models import Notification


@receiver(m2m_changed, sender=User.following.through)
def follow_notification(sender, instance, action, reverse, pk_set, **kwargs):
    if action != "post_add":
        return

    if reverse:
        recipient = instance
        sender_ids = pk_set
    else:
        recipient_ids = pk_set
        sender_ids = [instance.pk]

    if reverse:
        for sender_id in sender_ids:
            if sender_id != recipient.pk:
                Notification.objects.create(
                    recipient=recipient,
                    sender_id=sender_id,
                    notification_type="follow"
                )
    else:
        for recipient_id in recipient_ids:
            if recipient_id != instance.pk:
                Notification.objects.create(
                    recipient_id=recipient_id,
                    sender=instance,
                    notification_type="follow"
                )


@receiver(post_save, sender=Like)
def like_notification(sender, instance, created, **kwargs):
    if created and instance.post.author_id != instance.user_id:
        Notification.objects.create(
            recipient=instance.post.author,
            sender=instance.user,
            notification_type="like",
            post=instance.post
        )


@receiver(post_save, sender=Comment)
def comment_notification(sender, instance, created, **kwargs):
    if created and instance.post.author_id != instance.author_id:
        Notification.objects.create(
            recipient=instance.post.author,
            sender=instance.author,
            notification_type="comment",
            post=instance.post
        )


@receiver(post_save, sender=Post)
def share_notification(sender, instance, created, **kwargs):
    if not created or not instance.shared_from_id:
        return

    original = instance.shared_from

    if original.author_id != instance.author_id:
        Notification.objects.create(
            recipient=original.author,
            sender=instance.author,
            notification_type="share",
            post=original
        )


@receiver(post_save, sender=FriendRequest)
def friend_request_notification(sender, instance, created, **kwargs):
    if created and instance.status == "pending":
        Notification.objects.create(
            recipient=instance.to_user,
            sender=instance.from_user,
            notification_type="friend"
        )
