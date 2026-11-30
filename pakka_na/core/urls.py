from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("welcome/", views.enter_profile, name="enter_profile"),
    path("profile/switch/", views.switch_profile, name="switch_profile"),
    path("setup/", views.setup, name="setup"),
    path("pakkas/", views.all_pakkas, name="all_pakkas"),
    path("profile/edit/", views.edit_business, name="edit_business"),
    path("profile/fields/", views.edit_fields, name="edit_fields"),
    path("pakka/new/", views.new_pakka, name="new_pakka"),
    path("pakka/<uuid:record_id>/", views.capture, name="capture"),
    path("pakka/<uuid:record_id>/review/", views.review, name="review"),
    path("pakka/<uuid:record_id>/edit/", views.edit_saved, name="edit_saved"),
    path("api/pakka/<uuid:record_id>/transcript/", views.save_transcript, name="save_transcript"),
    path("healthz/", views.healthz, name="healthz"),
]
