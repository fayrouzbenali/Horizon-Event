from django.urls import path

from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('events/', views.event_list, name='event_list'),
    path('events/upcoming/', views.upcoming_events, name='upcoming_events'),
    path('events/add/', views.add_event, name='add_event'),
    path('events/details/<int:event_id>/', views.event_details, name='event_details'),
    path('events/edit/<int:event_id>/', views.edit_event, name='edit_event'),
    path('events/delete/<int:event_id>/', views.delete_event, name='delete_event'),
]
