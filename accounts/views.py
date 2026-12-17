from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import redirect, render
from accounts.forms import RegistrationForm


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Your account has been created.")
        return redirect("dashboard:home")
    return render(request, "accounts/register.html", {"form": form})
