from django.db import models

class Task(models.Model):
    title = models.CharField(max_length=255)
    due_date = models.DateField(null=True, blank=True)
    estimated_hours = models.FloatField(default=0.0)
    importance = models.PositiveSmallIntegerField(default=5)
    dependencies = models.ManyToManyField("self", symmetrical=False, blank=True, related_name="dependents")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
