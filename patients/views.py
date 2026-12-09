from rest_framework import generics

from .models import Patient
from .serializers import PatientSerializer


class PatientListCreateView(generics.ListCreateAPIView):
    """GET: patients created by the current user. POST: add a patient."""

    serializer_class = PatientSerializer

    def get_queryset(self):
        return Patient.objects.filter(created_by=self.request.user)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class PatientDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET / PUT / DELETE a single patient owned by the current user."""

    serializer_class = PatientSerializer
    http_method_names = ["get", "put", "delete", "head", "options"]

    def get_queryset(self):
        # Scoping the queryset means other users' patients return 404.
        return Patient.objects.filter(created_by=self.request.user)
