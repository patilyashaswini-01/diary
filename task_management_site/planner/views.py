from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from .forms import RegistrationForm, TaskFilterForm, TaskForm
from .models import Task


def register(request):
    if request.user.is_authenticated:
        return redirect("planner:dashboard")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome! Your account is ready.")
        return redirect("planner:dashboard")
    return render(request, "registration/register.html", {"form": form})


@login_required
def dashboard(request):
    tasks = Task.objects.filter(user=request.user)
    today = timezone.localdate()
    total = tasks.count()
    completed = tasks.filter(status=Task.Status.COMPLETED).count()
    context = {
        "total_tasks": total,
        "completed_tasks": completed,
        "pending_tasks": tasks.filter(status=Task.Status.PENDING).count(),
        "overdue_tasks": tasks.filter(
            due_date__lt=today
        ).exclude(status=Task.Status.COMPLETED).count(),
        "today_tasks": tasks.filter(due_date=today).order_by("due_time", "title"),
        "today_task_count": tasks.filter(due_date=today).count(),
        "completion_percentage": round(completed * 100 / total) if total else 0,
    }
    return render(request, "planner/dashboard.html", context)


@login_required
def task_list(request):
    user_tasks = Task.objects.filter(user=request.user)
    categories = (
        user_tasks.exclude(category="")
        .order_by("category")
        .values_list("category", flat=True)
        .distinct()
    )
    filter_form = TaskFilterForm(request.GET or None, categories=categories)
    tasks = user_tasks
    if filter_form.is_valid():
        filters = filter_form.cleaned_data
        if filters["q"]:
            tasks = tasks.filter(
                Q(title__icontains=filters["q"])
                | Q(description__icontains=filters["q"])
                | Q(category__icontains=filters["q"])
            )
        if filters["status"]:
            tasks = tasks.filter(status=filters["status"])
        if filters["priority"]:
            tasks = tasks.filter(priority=filters["priority"])
        if filters["category"]:
            tasks = tasks.filter(category=filters["category"])
        if filters["due"] == "today":
            tasks = tasks.filter(due_date=timezone.localdate())
        elif filters["due"] == "overdue":
            tasks = tasks.filter(due_date__lt=timezone.localdate()).exclude(
                status=Task.Status.COMPLETED
            )
    return render(
        request,
        "planner/task_list.html",
        {"tasks": tasks, "filter_form": filter_form},
    )


@login_required
def task_create(request):
    form = TaskForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        task = form.save(commit=False)
        task.user = request.user
        task.save()
        messages.success(request, "Task added.")
        return redirect("planner:detail", pk=task.pk)
    return render(request, "planner/task_form.html", {"form": form, "is_edit": False})


@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    form = TaskForm(request.POST or None, instance=task)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Task updated.")
        return redirect("planner:detail", pk=task.pk)
    return render(
        request,
        "planner/task_form.html",
        {"form": form, "task": task, "is_edit": True},
    )


@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    return render(request, "planner/task_detail.html", {"task": task})


@login_required
@require_http_methods(["GET", "POST"])
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == "POST":
        task.delete()
        messages.success(request, "Task deleted.")
        return redirect("planner:list")
    return render(request, "planner/task_confirm_delete.html", {"task": task})


@login_required
@require_POST
def task_set_status(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    status = request.POST.get("status", "")
    if status not in (Task.Status.PENDING, Task.Status.IN_PROGRESS, Task.Status.COMPLETED):
        messages.error(request, "Select a valid status.")
        return redirect("planner:detail", pk=task.pk)
    task.status = status
    task.save(update_fields=("status", "updated_at"))
    messages.success(request, "Task status updated.")
    if request.POST.get("next") == "detail":
        return redirect("planner:detail", pk=task.pk)
    return redirect("planner:list")
