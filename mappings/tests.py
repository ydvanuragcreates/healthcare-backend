"""End-to-end API tests covering every endpoint in the assignment."""
import secrets

from rest_framework import status
from rest_framework.test import APITestCase

# Generated per run so no credential is stored in the repository.
TEST_PASSWORD = secrets.token_urlsafe(16)


class HealthcareAPITests(APITestCase):
    def register(self, email, name="Test User", password=TEST_PASSWORD):
        return self.client.post(
            "/api/auth/register/", {"name": name, "email": email, "password": password}, format="json"
        )

    def login_as(self, email, password=TEST_PASSWORD):
        res = self.client.post("/api/auth/login/", {"email": email, "password": password}, format="json")
        self.assertEqual(res.status_code, status.HTTP_200_OK, res.data)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['tokens']['access']}")

    def setUp(self):
        self.register("alice@example.com", "Alice")
        self.register("bob@example.com", "Bob")
        self.login_as("alice@example.com")

    # ---- Auth -------------------------------------------------------------
    def test_register_validation(self):
        self.assertEqual(self.register("alice@example.com").status_code, 400)  # duplicate
        self.assertEqual(self.register("not-an-email").status_code, 400)
        self.assertEqual(self.register("c@example.com", password="123").status_code, 400)

    def test_login_wrong_password(self):
        self.client.credentials()
        res = self.client.post(
            "/api/auth/login/", {"email": "alice@example.com", "password": "nope"}, format="json"
        )
        self.assertEqual(res.status_code, 400)
        self.assertFalse(res.data["success"])

    def test_endpoints_require_auth(self):
        self.client.credentials()
        for url in ("/api/patients/", "/api/doctors/", "/api/mappings/"):
            self.assertEqual(self.client.get(url).status_code, 401)

    # ---- Patients ---------------------------------------------------------
    def test_patient_crud_and_isolation(self):
        res = self.client.post(
            "/api/patients/", {"name": "John", "age": 40, "gender": "male"}, format="json"
        )
        self.assertEqual(res.status_code, 201, res.data)
        pid = res.data["id"]

        self.assertEqual(len(self.client.get("/api/patients/").data), 1)
        self.assertEqual(self.client.get(f"/api/patients/{pid}/").data["name"], "John")

        res = self.client.put(
            f"/api/patients/{pid}/", {"name": "John Doe", "age": 41, "gender": "male"}, format="json"
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["age"], 41)

        self.assertEqual(
            self.client.post("/api/patients/", {"name": "X", "age": 999, "gender": "male"}, format="json").status_code,
            400,
        )

        # Bob cannot see or touch Alice's patient.
        self.login_as("bob@example.com")
        self.assertEqual(len(self.client.get("/api/patients/").data), 0)
        self.assertEqual(self.client.get(f"/api/patients/{pid}/").status_code, 404)
        self.assertEqual(self.client.delete(f"/api/patients/{pid}/").status_code, 404)

        self.login_as("alice@example.com")
        self.assertEqual(self.client.delete(f"/api/patients/{pid}/").status_code, 204)
        self.assertEqual(self.client.get(f"/api/patients/{pid}/").status_code, 404)

    # ---- Doctors ----------------------------------------------------------
    def test_doctor_crud(self):
        data = {"name": "Smith", "specialization": "Cardiology", "email": "smith@clinic.com"}
        res = self.client.post("/api/doctors/", data, format="json")
        self.assertEqual(res.status_code, 201, res.data)
        did = res.data["id"]

        self.assertEqual(self.client.post("/api/doctors/", data, format="json").status_code, 400)  # dup email

        # All authenticated users can list doctors; only the creator can modify.
        self.login_as("bob@example.com")
        self.assertEqual(len(self.client.get("/api/doctors/").data), 1)
        self.assertEqual(self.client.get(f"/api/doctors/{did}/").status_code, 200)
        self.assertEqual(self.client.delete(f"/api/doctors/{did}/").status_code, 403)

        self.login_as("alice@example.com")
        data["experience_years"] = 12
        res = self.client.put(f"/api/doctors/{did}/", data, format="json")
        self.assertEqual(res.status_code, 200, res.data)
        self.assertEqual(res.data["experience_years"], 12)
        self.assertEqual(self.client.delete(f"/api/doctors/{did}/").status_code, 204)

    # ---- Mappings ---------------------------------------------------------
    def test_mappings(self):
        pid = self.client.post(
            "/api/patients/", {"name": "Jane", "age": 30, "gender": "female"}, format="json"
        ).data["id"]
        d1 = self.client.post(
            "/api/doctors/", {"name": "A", "specialization": "ENT", "email": "a@c.com"}, format="json"
        ).data["id"]
        d2 = self.client.post(
            "/api/doctors/", {"name": "B", "specialization": "Skin", "email": "b@c.com"}, format="json"
        ).data["id"]

        res = self.client.post("/api/mappings/", {"patient": pid, "doctor": d1}, format="json")
        self.assertEqual(res.status_code, 201, res.data)
        m1 = res.data["id"]
        self.client.post("/api/mappings/", {"patient": pid, "doctor": d2}, format="json")

        # Duplicate and invalid ids are rejected.
        self.assertEqual(self.client.post("/api/mappings/", {"patient": pid, "doctor": d1}, format="json").status_code, 400)
        self.assertEqual(self.client.post("/api/mappings/", {"patient": pid, "doctor": 9999}, format="json").status_code, 400)

        self.assertEqual(len(self.client.get("/api/mappings/").data), 2)
        res = self.client.get(f"/api/mappings/{pid}/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data["doctors"]), 2)

        # Bob cannot assign doctors to Alice's patient or delete her mappings.
        self.login_as("bob@example.com")
        self.assertEqual(self.client.post("/api/mappings/", {"patient": pid, "doctor": d1}, format="json").status_code, 400)
        self.assertEqual(self.client.delete(f"/api/mappings/{m1}/").status_code, 404)

        self.login_as("alice@example.com")
        self.assertEqual(self.client.delete(f"/api/mappings/{m1}/").status_code, 200)
        self.assertEqual(len(self.client.get(f"/api/mappings/{pid}/").data["doctors"]), 1)
