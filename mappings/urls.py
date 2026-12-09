from django.urls import path

from .views import MappingByIdView, MappingListCreateView

urlpatterns = [
    path("", MappingListCreateView.as_view(), name="mapping-list"),
    path("<int:pk>/", MappingByIdView.as_view(), name="mapping-by-id"),
]
