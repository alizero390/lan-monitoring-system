from django.urls import path
from .views import topology_view

urlpatterns = [
    path("graph/", topology_view, name="topology"),
]
