from django.urls import path

from lab import views

urlpatterns = [
    path("", views.home, name="compare"),
    path("demo/<str:clip>.wav", views.demo_audio, name="demo-audio"),
    path("comparisons/", views.enqueue, name="enqueue"),
    path("comparisons/<uuid:job_id>/", views.result, name="result"),
]
