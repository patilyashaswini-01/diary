from django.urls import path
from mood.views import home

app_name = "mood"
urlpatterns = [path("", home, name="home")]
