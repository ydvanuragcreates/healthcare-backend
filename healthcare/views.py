from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@api_view(["GET"])
@permission_classes([AllowAny])
def api_root(request):
    """Public index of the API, so /api/ shows what is available."""
    base = request.build_absolute_uri("/api/")
    return Response(
        {
            "message": "Healthcare Backend API",
            "auth": "Send 'Authorization: Bearer <access_token>' on every endpoint except register and login.",
            "endpoints": {
                "register": {"method": "POST", "url": f"{base}auth/register/"},
                "login": {"method": "POST", "url": f"{base}auth/login/"},
                "token_refresh": {"method": "POST", "url": f"{base}auth/token/refresh/"},
                "patients": {"methods": "GET, POST", "url": f"{base}patients/"},
                "patient_detail": {"methods": "GET, PUT, DELETE", "url": f"{base}patients/<id>/"},
                "doctors": {"methods": "GET, POST", "url": f"{base}doctors/"},
                "doctor_detail": {"methods": "GET, PUT, DELETE", "url": f"{base}doctors/<id>/"},
                "mappings": {"methods": "GET, POST", "url": f"{base}mappings/"},
                "patient_doctors": {"method": "GET", "url": f"{base}mappings/<patient_id>/"},
                "mapping_delete": {"method": "DELETE", "url": f"{base}mappings/<id>/"},
            },
        }
    )
