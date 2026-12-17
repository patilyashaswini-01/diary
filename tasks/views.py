from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import TaskFilterForm, TaskForm
from .models import Task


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
        "tasks/task_list.html",
        {"tasks": tasks, "filter_form": filter_form},
    )


@login_required
def task_create(request):
    form = TaskForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        task = form.save(commit=False)
        task.user = request.user
        task.save()
        messages.success(request, "Your task has been added.")
        return redirect("tasks:detail", pk=task.pk)
    return render(request, "tasks/task_create.html", {"form": form})


@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    form = TaskForm(request.POST or None, instance=task)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your task has been updated.")
        return redirect("tasks:detail", pk=task.pk)
    return render(request, "tasks/task_edit.html", {"form": form, "task": task})


@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    return render(request, "tasks/task_detail.html", {"task": task})


@login_required
@require_POST
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.delete()
    messages.success(request, "Your task has been deleted.")
    return redirect("tasks:list")


@login_required
@require_POST
def task_complete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    status = request.POST.get("status", Task.Status.COMPLETED)
    if status not in (Task.Status.PENDING, Task.Status.COMPLETED):
        messages.error(request, "Choose a valid task status.")
        return redirect("tasks:detail", pk=task.pk)
    task.status = status
    task.save(update_fields=("status", "updated_at"))
    if status == Task.Status.COMPLETED:
        messages.success(request, "Task marked as completed.")
    else:
        messages.success(request, "Task marked as pending.")
    return redirect("tasks:list")
