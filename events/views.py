from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import EventForm
from .models import Event


def dashboard(request):
    """Homepage: statistics and the next three events."""
    today = timezone.localdate()
    upcoming_events = Event.objects.filter(event_date__gte=today)

    context = {
        'today': today,
        'total_count': Event.objects.count(),
        'upcoming_count': upcoming_events.count(),
        'past_count': Event.objects.filter(event_date__lt=today).count(),
        'next_events': upcoming_events.order_by('event_date')[:3],
    }
    return render(request, 'events/dashboard.html', context)


def event_list(request):
    """Every event, sorted by date."""
    context = {
        'today': timezone.localdate(),
        'events': Event.objects.order_by('event_date'),
    }
    return render(request, 'events/event_list.html', context)


def upcoming_events(request):
    """Only the events scheduled for today or later."""
    today = timezone.localdate()
    context = {
        'today': today,
        'events': Event.objects.filter(event_date__gte=today).order_by('event_date'),
    }
    return render(request, 'events/upcoming_events.html', context)


def event_details(request, event_id):
    """All the information about one event."""
    context = {
        'today': timezone.localdate(),
        'event': get_object_or_404(Event, id=event_id),
    }
    return render(request, 'events/event_details.html', context)


def add_event(request):
    """Display the empty form (GET) or save a new event (POST)."""
    if request.method == 'POST':
        # request.FILES contains the uploaded poster.
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save()
            messages.success(request, f'“{event.title}” was created.')
            return redirect('event_details', event_id=event.id)
        messages.error(request, 'The event was not saved. Please correct the errors below.')
    else:
        form = EventForm()

    return render(request, 'events/event_form.html', {'form': form})


def edit_event(request, event_id):
    """Display the form filled with the current data (GET) or save the changes (POST)."""
    event = get_object_or_404(Event, id=event_id)
    old_poster = event.poster.name

    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            event = form.save()
            # Remove the previous image when it was replaced or cleared.
            if old_poster and old_poster != event.poster.name:
                event.poster.storage.delete(old_poster)
            messages.success(request, f'“{event.title}” was updated.')
            return redirect('event_details', event_id=event.id)
        messages.error(request, 'The changes were not saved. Please correct the errors below.')
    else:
        form = EventForm(instance=event)

    return render(request, 'events/event_form.html', {'form': form, 'event_id': event_id})


def delete_event(request, event_id):
    """Ask for a confirmation (GET), then delete the event (POST only)."""
    event = get_object_or_404(Event, id=event_id)

    if request.method == 'POST':
        title = event.title
        if event.poster:
            event.poster.delete(save=False)
        event.delete()
        messages.success(request, f'“{title}” was deleted.')
        return redirect('event_list')

    return render(request, 'events/event_confirm_delete.html', {'event': event})
