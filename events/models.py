from django.core.validators import MinValueValidator
from django.db import models


class Event(models.Model):
    """An academic or extracurricular event organised at HORIZON School."""

    CATEGORY_CHOICES = [
        ('Conference', 'Conference'),
        ('Workshop', 'Workshop'),
        ('Seminar', 'Seminar'),
        ('Competition', 'Competition'),
        ('Training', 'Training'),
    ]

    # The "id" primary key is added automatically by Django.
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES)
    organizer = models.CharField(max_length=150)
    location = models.CharField(max_length=200)
    event_date = models.DateField()
    capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    description = models.TextField()
    poster = models.ImageField(upload_to='posters/', blank=True)

    class Meta:
        ordering = ['event_date', 'title']

    def __str__(self):
        return f'{self.title} ({self.event_date})'
