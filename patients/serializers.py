import re

from rest_framework import serializers

from .models import Patient

PHONE_RE = re.compile(r"^\+?[0-9\s\-]{7,20}$")


class PatientSerializer(serializers.ModelSerializer):
    created_by = serializers.ReadOnlyField(source="created_by.email")

    class Meta:
        model = Patient
        fields = (
            "id", "name", "age", "gender", "phone", "address", "medical_history",
            "created_by", "created_at", "updated_at",
        )
        read_only_fields = ("id", "created_by", "created_at", "updated_at")

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Name cannot be blank.")
        return value

    def validate_age(self, value):
        if value > 150:
            raise serializers.ValidationError("Age must be between 0 and 150.")
        return value

    def validate_phone(self, value):
        if value and not PHONE_RE.match(value):
            raise serializers.ValidationError("Enter a valid phone number.")
        return value
