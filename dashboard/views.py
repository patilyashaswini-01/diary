from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone

from tasks.models import Task


@login_required
def home(request):
    user_tasks = Task.objects.filter(user=request.user)
    today = timezone.localdate()
    total_tasks = user_tasks.count()
    completed_tasks = user_tasks.filter(status=Task.Status.COMPLETED).count()
    context = {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": user_tasks.filter(status=Task.Status.PENDING).count(),
        "overdue_tasks": user_tasks.filter(
            due_date__lt=today
        ).exclude(status=Task.Status.COMPLETED).count(),
        "today_tasks": user_tasks.filter(due_date=today).order_by("due_time", "title"),
        "today_task_count": user_tasks.filter(due_date=today).count(),
        "completion_percentage": (
            round(completed_tasks * 100 / total_tasks) if total_tasks else 0
        ),
    }
    return render(request, "dashboard/starter_home.html", context)
