from rest_framework import generics, permissions

from .models import Doctor
from .serializers import DoctorSerializer


class IsCreatorOrReadOnly(permissions.BasePermission):
    """Any authenticated user can view doctors; only the creator can change or delete one."""

    message = "You can only modify doctors you created."

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.created_by_id == request.user.id


class DoctorListCreateView(generics.ListCreateAPIView):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class DoctorDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [permissions.IsAuthenticated, IsCreatorOrReadOnly]
    http_method_names = ["get", "put", "delete", "head", "options"]
