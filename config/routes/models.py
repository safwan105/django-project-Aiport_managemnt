from django.db import models

class Airport(models.Model):
    code = models.CharField(max_length=10, unique=True)

    def __str__(self):
        return self.code


class AirportRoute(models.Model):
    LEFT = 'LEFT'
    RIGHT = 'RIGHT'

    POSITION_CHOICES = [
        (LEFT, 'Left'),
        (RIGHT, 'Right'),
    ]

    parent = models.ForeignKey(
        Airport,
        related_name='routes',
        on_delete=models.CASCADE
    )
    child = models.ForeignKey(
        Airport,
        related_name='connected_to',
        on_delete=models.CASCADE
    )
    position = models.CharField(
        max_length=5,
        choices=POSITION_CHOICES
    )
    duration = models.PositiveIntegerField(help_text="Distance or duration")

    class Meta:
        unique_together = ('parent', 'position')

    def __str__(self):
        return f"{self.parent} -> {self.child} ({self.position})"
