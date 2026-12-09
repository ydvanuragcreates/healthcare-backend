from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from patients.models import Patient

from .models import PatientDoctorMapping
from .serializers import MappingSerializer, PatientDoctorsSerializer


def user_mappings(user):
    return PatientDoctorMapping.objects.filter(patient__created_by=user).select_related("patient", "doctor")


class MappingListCreateView(generics.ListCreateAPIView):
    """GET: all mappings for the current user's patients. POST: assign a doctor to a patient."""

    serializer_class = MappingSerializer

    def get_queryset(self):
        return user_mappings(self.request.user)

    def perform_create(self, serializer):
        serializer.save(assigned_by=self.request.user)


class MappingByIdView(APIView):
    """
    The assignment gives the same URL shape two meanings:
      GET    /api/mappings/<patient_id>/ -> doctors assigned to that patient
      DELETE /api/mappings/<id>/         -> remove that mapping
    """

    def get(self, request, pk):
        patient = get_object_or_404(Patient, pk=pk, created_by=request.user)
        mappings = user_mappings(request.user).filter(patient=patient)
        return Response(
            {
                "patient_id": patient.id,
                "patient_name": patient.name,
                "doctors": PatientDoctorsSerializer(mappings, many=True).data,
            }
        )

    def delete(self, request, pk):
        mapping = get_object_or_404(user_mappings(request.user), pk=pk)
        mapping.delete()
        return Response(
            {"success": True, "message": "Doctor removed from patient."},
            status=status.HTTP_200_OK,
        )
