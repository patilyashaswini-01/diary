from django.urls import path
from diary.views import home

app_name = "diary"
urlpatterns = [path("", home, name="home")]
