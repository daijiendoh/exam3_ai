from django.db import models
from django.contrib.auth.models import User

class AnswerSeries(models.TextChoices):
    A1 = "A1", "解答シリーズA1"
    A2 = "A2", "解答シリーズA2"
    A3 = "A3", "解答シリーズA3"
    B1 = "B1", "解答シリーズB1"
    B2 = "B2", "解答シリーズB2"
    B3 = "B3", "解答シリーズB3"

class StudentAnswer(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    series = models.CharField(max_length=2, choices=AnswerSeries.choices)
    student_code = models.CharField(max_length=20)
    name = models.CharField(max_length=50)
    q1 = models.TextField(blank=True)
    q2 = models.TextField(blank=True)
    q3 = models.TextField(blank=True)
    q4 = models.TextField(blank=True)
    q5 = models.TextField(blank=True)
    submitted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'series')

    def __str__(self):
        return f"{self.student.username} - {self.series}"

