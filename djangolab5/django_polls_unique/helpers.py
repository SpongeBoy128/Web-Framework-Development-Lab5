import datetime
from django.utils import timezone
from django_polls_unique import views
from django.test import TestCase
from .models import Question

def create_question(question_text, days):
    time = timezone.now() + datetime.timedelta(days=30)
    return Question.objects.create(question_text=question_text, pub_date=time)

def example_header():
    pass