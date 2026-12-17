from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Task


class StandaloneTaskManagerTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(username="planner", password="Strong-test-pass-71")
        self.other_user = user_model.objects.create_user(
            username="other",
            password="Strong-test-pass-72",
        )
        self.task = Task.objects.create(
            user=self.user,
            title="Prepare notes",
            due_date=timezone.localdate() + timedelta(days=1),
            priority=Task.Priority.HIGH,
        )

    def test_registration_signs_user_in(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "newplanner",
                "password1": "A-strong-example-password-329!",
                "password2": "A-strong-example-password-329!",
            },
        )
        self.assertRedirects(response, reverse("planner:dashboard"))
        self.assertTrue(get_user_model().objects.filter(username="newplanner").exists())

    def test_login_page_renders_and_login_redirects_to_dashboard(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="input"')
        response = self.client.post(
            reverse("login"),
            {"username": "planner", "password": "Strong-test-pass-71"},
        )
        self.assertRedirects(response, reverse("planner:dashboard"))

    def test_all_planner_pages_require_authentication(self):
        for route in ("planner:dashboard", "planner:list", "planner:create"):
            with self.subTest(route=route):
                response = self.client.get(reverse(route))
                self.assertEqual(response.status_code, 302)
                self.assertIn(reverse("login"), response.url)

    def test_task_create_edit_status_and_delete(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("planner:create"),
            {
                "title": "Plan a walk",
                "description": "Choose a quiet park",
                "due_date": timezone.localdate().isoformat(),
                "due_time": "09:30",
                "priority": Task.Priority.MEDIUM,
                "status": Task.Status.PENDING,
                "category": "Personal",
            },
        )
        created = Task.objects.get(user=self.user, title="Plan a walk")
        self.assertRedirects(response, reverse("planner:detail", args=(created.pk,)))

        response = self.client.post(
            reverse("planner:edit", args=(created.pk,)),
            {
                "title": "Plan a long walk",
                "description": "Choose a quiet park",
                "due_date": "",
                "due_time": "",
                "priority": Task.Priority.HIGH,
                "status": Task.Status.IN_PROGRESS,
                "category": "Personal",
            },
        )
        created.refresh_from_db()
        self.assertRedirects(response, reverse("planner:detail", args=(created.pk,)))
        self.assertEqual(created.title, "Plan a long walk")
        self.assertEqual(created.status, Task.Status.IN_PROGRESS)

        response = self.client.post(
            reverse("planner:set_status", args=(created.pk,)),
            {"status": Task.Status.COMPLETED, "next": "detail"},
        )
        created.refresh_from_db()
        self.assertEqual(created.status, Task.Status.COMPLETED)
        self.assertRedirects(response, reverse("planner:detail", args=(created.pk,)))

        response = self.client.post(reverse("planner:delete", args=(created.pk,)))
        self.assertFalse(Task.objects.filter(pk=created.pk).exists())
        self.assertRedirects(response, reverse("planner:list"))

    def test_users_cannot_access_another_users_task(self):
        self.client.force_login(self.other_user)
        for route in ("planner:detail", "planner:edit", "planner:delete"):
            with self.subTest(route=route):
                response = self.client.get(reverse(route, args=(self.task.pk,)))
                self.assertEqual(response.status_code, 404)
        response = self.client.post(
            reverse("planner:set_status", args=(self.task.pk,)),
            {"status": Task.Status.COMPLETED},
        )
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Task.objects.filter(pk=self.task.pk).exists())

    def test_filters_and_dashboard_statistics(self):
        today = timezone.localdate()
        Task.objects.create(
            user=self.user,
            title="Finish report",
            due_date=today,
            status=Task.Status.COMPLETED,
            priority=Task.Priority.LOW,
            category="Work",
        )
        Task.objects.create(
            user=self.user,
            title="Old reminder",
            due_date=today - timedelta(days=2),
            status=Task.Status.PENDING,
        )
        self.client.force_login(self.user)
        response = self.client.get(
            reverse("planner:list"),
            {"q": "report", "status": Task.Status.COMPLETED, "priority": Task.Priority.LOW},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["tasks"]), [Task.objects.get(title="Finish report")])

        response = self.client.get(reverse("planner:dashboard"))
        self.assertEqual(response.context["total_tasks"], 3)
        self.assertEqual(response.context["completed_tasks"], 1)
        self.assertEqual(response.context["pending_tasks"], 2)
        self.assertEqual(response.context["overdue_tasks"], 1)
        self.assertEqual(response.context["today_task_count"], 1)
        self.assertEqual(response.context["completion_percentage"], 33)

    def test_task_forms_reject_invalid_values_and_delete_needs_post(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("planner:create"),
            {"title": "Bad task", "priority": "urgent", "status": "invalid"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Task.objects.filter(title="Bad task").exists())
        response = self.client.get(reverse("planner:delete", args=(self.task.pk,)))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Task.objects.filter(pk=self.task.pk).exists())

    def test_dashboard_and_task_screens_render(self):
        self.client.force_login(self.user)
        urls = (
            reverse("planner:dashboard"),
            reverse("planner:list"),
            reverse("planner:create"),
            reverse("planner:edit", args=(self.task.pk,)),
            reverse("planner:detail", args=(self.task.pk,)),
            reverse("planner:delete", args=(self.task.pk,)),
        )
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)
