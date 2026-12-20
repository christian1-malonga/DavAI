from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("api/chat/", views.chat, name="chat"),
    path("api/medicines/", views.MedicineList.as_view(), name="medicines"),
    path("api/medicines/<slug:slug>/", views.MedicineDetail.as_view(), name="medicine"),
]
