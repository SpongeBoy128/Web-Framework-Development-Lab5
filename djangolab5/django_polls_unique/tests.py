import datetime

from django.test import TestCase
from django.utils import timezone
from django.urls import reverse

from .models import Question, Choice
from .views import index
from .helpers import create_question
from datetime import timedelta

class QuestionModelTests(TestCase):
    def test_str(self):
        question = Question(question_test="Sample Question")
        self.assertEqual(str(question), "Sample Question")

    def test_was_published_recently_with_future_question(self):
        time = timezone.now() + datetime.timedelta(days=30)
        future_question = Question(pub_date=time)
        self.assertIs(future_question.was_published_recently(), False)

    def test_was_published_recently_with_old_question(self):
        time = timezone.now() - datetime.timedelta(days=1, seconds=1)
        old_question = Question(pub_date=time)
        self.assertIs(old_question.was_published_recently(), False)

    def test_was_published_recently_with_recent_question(self):
        time = timezone.now() - datetime.timedelta(hours=23, minutes=59, seconds=59)
        recent_question = Question(pub_date=time)
        self.assertIs(recent_question.was_published_recently(), True)

    def create_question(question_text, days):
        time = timezone.now() + datetime.timedelta(days=days)
        return Question.objects.create(question_text=question_text, pub_date=time)
    
class QuestionIndexViewTests(TestCase):
    def test_no_questions(self):
        response = self.client.get(reverse("polls:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No polls are available.")
        self.assertQuerySetEqual(response.context["latest_question_list"], [])

    def test_past_question(self):
        question = create_question(question_text="Past question.", days=-30)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(
            response.context["latest_question_list"],
            [question]
        )

    def test_future_question(self):
        create_question(question_text="Future question.", days=30)
        response = self.client.get(reverse("polls:index"))
        self.assertContains(response, "No polls are available.")
        self.assertQuerySetEqual(response.context["latest_question_list"], [])

    def test_future_question_and_past_question(self):
        question = create_question(question_text="Past question.", days=-30)
        create_question(question_text="Future question.", days=30)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(
            response.context["latest_question_list"],
            [question]
        )

    def test_two_past_questions(self):
        question1 = create_question(question_text="Past question 1.", days=-30)
        question2 = create_question(question_text="Past question 2.", days=-5)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(
            response.context["latest_question_list"],
            [question2, question1],
        )

class QuestionDetailViewTests(TestCase):
    def test_future_question(self):
        future_question = create_question(question_text="Future question.", days=5)
        url = reverse("polls:detail", args=[future_question.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_past_question(self):
        past_question = create_question(question_text="Past question.", days =-5)
        url = reverse("polls:detail", args=[past_question.id])
        response = self.client.get(url)
        self.assertContains(response, past_question.question_text)

    def test_detail_view_with_future_question(self):
        future_question = Question.objects.create(
            question_text="Future question.",
            pub_date=timezone.now() + timedelta(days=5)
        )
        url = reverse('polls:detail', args=[future_question.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_detail_view_with_past_question(self):
        past_question = Question.objects.create(
            question_text="Past question.",
            pub_date=timezone.now() + timedelta(days=5)
        )
        url = reverse('polls:detail', args=[past_question.id])
        response = self.client.get(url)
        self.assertContains(response, past_question.question_text)

class IndexViewTests(TestCase):
    def test_index_view_status_code(self):
        response = self.client.get('/polls/')
        self.assertEqual(response.status_code, 200)

    def test_index_view_uses_correct_template(self):
        response = self.client.get(reverse('polls:index'))
        self.assertTemplateUsed(response, 'polls/index.html')

    def test_index_view_with_multiple_questions(self):
        question1 = Question.objects.create(
            question_text="Question 1",
            pub_date=timezone.now() - timedelta(days=2)
        )
        question2 = Question.objects.create(
            question_text="Question 2",
            pub_date=timezone.now() - timedelta(days=1)
        )
        response = self.client.get(reverse('polls:index'))
        self.assertQuerySetEqual(
            response.context['latest_question_list'],
            [repr(question2), repr(question1)]
        )

class VoteViewTests(TestCase):
    def setUp(self):
        self.past_question = Question.objects.create(
            question_text="Past question for voting?",
            pub_date=timezone.now() - timedelta(days=1)
        )
        self.choice1 = Choice.objects.create(
            question=self.past_question,
            choice_text="Choice 1",
            votes=0
        )
        self.choice2 = Choice.objects.create(
            question=self.past_question,
            choice_text="Choice 2",
            votes=0
        )
        self.future_question = Question.objects.create(
            question_text="Future question for voting?",
            pub_date=timezone.now() + timedelta(days=1)
        )
        self.future_choice = Choice.objects.create(
            question=self.future_question,
            choice_text="Future choice",
            votes=0
        )

    def test_vote_post_redirects_on_valid_choice(self):
        url = reverse('polls:vote', args=[self.past_question.id])
        response = self.client.post(url, {'choice': self.choice1.id})
        self.assertIn(response.status_code, [301, 302])
        self.choice1.refresh_from_db()
        self.assertEqual(self.choice1.votes, 1)

    def test_vote_post_with_no_choice_selected(self):
        url = reverse('polls:vote', args=[self.past_question.id])
        response = self.client.post(url, {})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "You didn't select a choice.")

    def test_vote_post_with_invalid_choice(self):
        url = reverse('polls:vote', args=[self.past_question.id])
        invalid_choice_id = 9999
        response = self.client.post(url, {'choice': invalid_choice_id})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "You didn't select a choice.")

    def test_vote_get_method_not_allowed(self):
        url = reverse('polls:vote', args=[self.past_question.id])
        response = self.client.get(url)
        self.assertIn(response.status_code, [302, 405])

    def test_vote_on_future_question_returns_404(self):
        url = reverse('polls:vote', args=[self.future_question.id])
        invalid_choice_id = 9999
        response = self.client.post(url, {'choice': invalid_choice_id})
        self.assertEqual(response.status_code, 404)

    def test_vote_increments_only_selected_choice(self):
        url = reverse('polls:vote', args=[self.past_question.id])
        response = self.client.post(url, {'choice': self.choice2.id})
        self.assertIn(response.status_code, [301, 302])
        self.choice2.refresh_from_db()
        self.choice1.refresh_from_db()
        self.assertEqual(self.choice2.votes, 1)
        self.assertEqual(self.choice1.votes, 0)