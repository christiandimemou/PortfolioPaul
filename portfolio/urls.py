from django.urls import path

from . import views


urlpatterns = [
    path("", views.home, name="home"),
    path("a-propos/", views.about, name="about"),
    path("experience/", views.experience, name="experience"),
    path("expertise/", views.expertise, name="expertise"),
    path("services/", views.services, name="services"),
    path("projets/", views.projects, name="projects"),
    path("projets/<slug:slug>/", views.project_detail, name="project_detail"),
    path("parcours/", views.parcours, name="parcours"),
    path("me-contacter/", views.contact, name="contact"),


]