from django.contrib import admin

from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'event_date', 'location', 'capacity')
    list_filter = ('category', 'event_date')
    search_fields = ('title', 'organizer', 'location')
