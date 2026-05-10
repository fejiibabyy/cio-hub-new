from django.urls import path
from . import views

urlpatterns = [
    path('cios/', views.cio_list, name='cio_list'),
    path('cios/add/', views.cio_add, name='cio_add'),
    path('cios/<int:cio_id>/', views.cio_detail, name='cio_detail'),
    path('cios/<int:cio_id>/dashboard/', views.cio_dashboard, name='cio_dashboard'),
    path('cios/<int:cio_id>/applications/', views.applications, name='applications'),
    path('member/<int:member_id>/', views.member_profile, name='member_profile'),

    path('messages/', views.inbox, name='inbox'),
    path('messages/conversation/<int:recipient_id>/', views.conversation, name='conversation'),
    path('member/<int:recipient_id>/message/', views.send_message, name='send_message'),
    path('cios/<int:cio_id>/message/', views.message_cio, name='message_cio'),

    path('cio/documents/', views.documents_view, name='documents'),
    path('cio/upload/', views.file_upload_view, name='file_upload'),
    path('cio/upload/delete/<int:file_id>/', views.file_upload_delete_view, name='file_upload_delete'),

    path('users/', views.user_list, name='user_admin_list'),

    path('cios/<int:cio_id>/edit/', views.edit_cio, name='edit_cio'),
    path('cios/<int:cio_id>/events/create/', views.create_event, name='create_event'),

    path('events/', views.all_events, name='all_events'),
    path('my-events/', views.my_events, name='my_events'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
]