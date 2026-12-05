
from django.urls import path

from . import views


urlpatterns = [

    path(
        "",
        views.group_list,
        name="group_list"
    ),

    path(
        "create/",
        views.group_create,
        name="group_create"
    ),

    path(
        "<int:group_id>/",
        views.group_detail,
        name="group_detail"
    ),

    path(
        "<int:group_id>/join/",
        views.group_join,
        name="group_join"
    ),

    path(
        "<int:group_id>/leave/",
        views.group_leave,
        name="group_leave"
    ),

    path(
        "<int:group_id>/post/",
        views.group_post_create,
        name="group_post_create"
    ),

    path(
        "<int:group_id>/message/",
        views.group_message_send,
        name="group_message_send"
    ),

    path(
        "<int:group_id>/request/<int:user_id>/",
        views.group_request_action,
        name="group_request_action"
    ),


    path(
        "<int:group_id>/remove/<int:user_id>/",
        views.group_member_remove,
        name="group_member_remove"
    ),

]
