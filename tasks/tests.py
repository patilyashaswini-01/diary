from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Task


class TaskViewsTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(username="diarist", password="test-pass-123")
        self.other_user = user_model.objects.create_user(
            username="another-diarist",
            password="test-pass-123",
        )
        self.task = Task.objects.create(
            user=self.user,
            title="Read a chapter",
            description="Before bed",
            due_date=timezone.localdate() + timedelta(days=1),
            priority=Task.Priority.HIGH,
            category="Personal",
        )

    def test_task_pages_require_login(self):
        response = self.client.get(reverse("tasks:list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)

    def test_create_edit_complete_pending_and_delete(self):
        self.client.force_login(self.user)
        create_response = self.client.post(
            reverse("tasks:create"),
            {
                "title": "Plan a walk",
                "description": "Pick a park",
                "due_date": "",
                "due_time": "",
                "priority": Task.Priority.MEDIUM,
                "status": Task.Status.PENDING,
                "category": "Wellbeing",
            },
        )
        created_task = Task.objects.get(title="Plan a walk", user=self.user)
        self.assertRedirects(
            create_response,
            reverse("tasks:detail", args=(created_task.pk,)),
        )

        edit_response = self.client.post(
            reverse("tasks:edit", args=(created_task.pk,)),
            {
                "title": "Plan a long walk",
                "description": "Pick a park",
                "due_date": timezone.localdate().isoformat(),
                "due_time": "09:30",
                "priority": Task.Priority.HIGH,
                "status": Task.Status.IN_PROGRESS,
                "category": "Wellbeing",
            },
        )
        created_task.refresh_from_db()
        self.assertRedirects(
            edit_response,
            reverse("tasks:detail", args=(created_task.pk,)),
        )
        self.assertEqual(created_task.title, "Plan a long walk")
        self.assertEqual(created_task.status, Task.Status.IN_PROGRESS)

        complete_response = self.client.post(
            reverse("tasks:complete", args=(created_task.pk,)),
            {"status": Task.Status.COMPLETED},
        )
        created_task.refresh_from_db()
        self.assertEqual(created_task.status, Task.Status.COMPLETED)
        self.assertRedirects(complete_response, reverse("tasks:list"))

        pending_response = self.client.post(
            reverse("tasks:complete", args=(created_task.pk,)),
            {"status": Task.Status.PENDING},
        )
        created_task.refresh_from_db()
        self.assertEqual(created_task.status, Task.Status.PENDING)
        self.assertRedirects(pending_response, reverse("tasks:list"))

        delete_response = self.client.post(reverse("tasks:delete", args=(created_task.pk,)))
        self.assertFalse(Task.objects.filter(pk=created_task.pk).exists())
        self.assertRedirects(delete_response, reverse("tasks:list"))

    def test_list_search_and_filters_only_include_current_users_tasks(self):
        Task.objects.create(
            user=self.other_user,
            title="Secret task",
            priority=Task.Priority.HIGH,
        )
        Task.objects.create(
            user=self.user,
            title="Prepare notes",
            priority=Task.Priority.LOW,
            status=Task.Status.COMPLETED,
        )
        self.client.force_login(self.user)
        response = self.client.get(
            reverse("tasks:list"),
            {"q": "notes", "status": Task.Status.COMPLETED, "priority": Task.Priority.LOW},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context["tasks"].values_list("title", flat=True)),
            ["Prepare notes"],
        )
        self.assertNotContains(response, "Secret task")

    def test_other_users_cannot_view_edit_complete_or_delete_tasks(self):
        self.client.force_login(self.other_user)
        for route in ("detail", "edit"):
            response = self.client.get(reverse(f"tasks:{route}", args=(self.task.pk,)))
            self.assertEqual(response.status_code, 404)
        for route in ("complete", "delete"):
            response = self.client.post(reverse(f"tasks:{route}", args=(self.task.pk,)))
            self.assertEqual(response.status_code, 404)
        self.assertTrue(Task.objects.filter(pk=self.task.pk).exists())

    def test_delete_and_completion_require_post(self):
        self.client.force_login(self.user)
        self.assertEqual(
            self.client.get(reverse("tasks:delete", args=(self.task.pk,))).status_code,
            405,
        )
        self.assertEqual(
            self.client.get(reverse("tasks:complete", args=(self.task.pk,))).status_code,
            405,
        )

    def test_create_rejects_invalid_priority(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("tasks:create"),
            {
                "title": "Invalid priority",
                "priority": "urgent",
                "status": Task.Status.PENDING,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Task.objects.filter(title="Invalid priority").exists())

    def test_owner_task_pages_and_dashboard_render(self):
        self.client.force_login(self.user)
        urls = (
            reverse("tasks:list"),
            reverse("tasks:create"),
            reverse("tasks:edit", args=(self.task.pk,)),
            reverse("tasks:detail", args=(self.task.pk,)),
            reverse("dashboard:home"),
        )
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_dashboard_shows_task_statistics(self):
        today = timezone.localdate()
        Task.objects.create(
            user=self.user,
            title="Completed today",
            due_date=today,
            status=Task.Status.COMPLETED,
        )
        Task.objects.create(
            user=self.user,
            title="Overdue",
            due_date=today - timedelta(days=1),
            status=Task.Status.PENDING,
        )
        self.client.force_login(self.user)

        response = self.client.get(reverse("dashboard:home"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_tasks"], 3)
        self.assertEqual(response.context["completed_tasks"], 1)
        self.assertEqual(response.context["pending_tasks"], 2)
        self.assertEqual(response.context["overdue_tasks"], 1)
        self.assertEqual(response.context["today_task_count"], 1)
        self.assertEqual(response.context["completion_percentage"], 33)
