from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = (
            "title",
            "description",
            "due_date",
            "due_time",
            "priority",
            "status",
            "category",
        )
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "What needs doing?"}),
            "description": forms.Textarea(
                attrs={"rows": 5, "placeholder": "Add details to help you get started"}
            ),
            "due_date": forms.DateInput(attrs={"type": "date"}),
            "due_time": forms.TimeInput(attrs={"type": "time"}),
            "category": forms.TextInput(attrs={"placeholder": "e.g. Work, Home"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = (
                "select" if isinstance(field.widget, forms.Select) else "input"
            )


class TaskFilterForm(forms.Form):
    q = forms.CharField(
        required=False,
        max_length=100,
        label="Search",
        widget=forms.TextInput(attrs={"placeholder": "Search tasks"}),
    )
    status = forms.ChoiceField(
        required=False,
        choices=(("", "All statuses"),) + tuple(Task.Status.choices),
    )
    priority = forms.ChoiceField(
        required=False,
        choices=(("", "All priorities"),) + tuple(Task.Priority.choices),
    )
    category = forms.CharField(required=False, max_length=100)
    due = forms.ChoiceField(
        required=False,
        choices=(("", "Any date"), ("today", "Due today"), ("overdue", "Overdue")),
    )

    def __init__(self, *args, categories=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].widget = forms.Select(
            choices=(("", "All categories"),) + tuple((item, item) for item in categories)
        )
        for field in self.fields.values():
            field.widget.attrs["class"] = (
                "select" if isinstance(field.widget, forms.Select) else "input"
            )


class RegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username",)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "input"


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "input"
