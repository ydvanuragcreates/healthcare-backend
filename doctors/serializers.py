import re

from rest_framework import serializers

from .models import Doctor

PHONE_RE = re.compile(r"^\+?[0-9\s\-]{7,20}$")


class DoctorSerializer(serializers.ModelSerializer):
    created_by = serializers.ReadOnlyField(source="created_by.email")

    class Meta:
        model = Doctor
        fields = (
            "id", "name", "specialization", "email", "phone", "experience_years",
            "created_by", "created_at", "updated_at",
        )
        read_only_fields = ("id", "created_by", "created_at", "updated_at")

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Name cannot be blank.")
        return value

    def validate_email(self, value):
        value = value.strip().lower()
        qs = Doctor.objects.filter(email__iexact=value)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A doctor with this email already exists.")
        return value

    def validate_phone(self, value):
        if value and not PHONE_RE.match(value):
            raise serializers.ValidationError("Enter a valid phone number.")
        return value

    def validate_experience_years(self, value):
        if value > 80:
            raise serializers.ValidationError("Experience must be between 0 and 80 years.")
        return value
