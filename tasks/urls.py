from django.urls import path

from . import views

app_name = "tasks"
urlpatterns = [
    path("", views.task_list, name="list"),
    path("add/", views.task_create, name="create"),
    path("edit/<int:pk>/", views.task_edit, name="edit"),
    path("delete/<int:pk>/", views.task_delete, name="delete"),
    path("complete/<int:pk>/", views.task_complete, name="complete"),
    path("detail/<int:pk>/", views.task_detail, name="detail"),
]
