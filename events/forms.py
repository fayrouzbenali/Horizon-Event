from django import forms

from .models import Event


class EventForm(forms.ModelForm):
    """Form used both to create and to modify an event."""

    capacity = forms.IntegerField(
        min_value=1,
        error_messages={'min_value': 'Capacity must be greater than zero.'},
    )

    class Meta:
        model = Event
        fields = [
            'title',
            'category',
            'organizer',
            'location',
            'event_date',
            'capacity',
            'description',
            'poster',
        ]
        widgets = {
            # The browser date picker only understands the YYYY-MM-DD format.
            'event_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'description': forms.Textarea(attrs={'rows': 6}),
        }
        help_texts = {
            'poster': 'Optional. JPG, PNG or WebP image.',
        }
