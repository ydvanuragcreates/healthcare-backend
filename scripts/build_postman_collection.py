"""Generates postman/Healthcare_API.postman_collection.json (Postman v2.1 format)."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "postman" / "Healthcare_API.postman_collection.json"


def script(lines):
    return [{"listen": "test", "script": {"type": "text/javascript", "exec": lines}}]


def save_id(var):
    return script([
        f"pm.test('Created (201)', () => pm.response.to.have.status(201));",
        f"if (pm.response.code === 201) {{ pm.collectionVariables.set('{var}', pm.response.json().id); }}",
    ])


def expect(code):
    return script([f"pm.test('Status {code}', () => pm.response.to.have.status({code}));"])


def req(name, method, path, body=None, auth=True, events=None, description=""):
    request = {
        "method": method,
        "header": [{"key": "Content-Type", "value": "application/json"}] if body is not None else [],
        "url": {
            "raw": "{{base_url}}/" + path,
            "host": ["{{base_url}}"],
            "path": [p for p in path.split("/") if p] + [""],
        },
        "description": description,
    }
    if body is not None:
        request["body"] = {"mode": "raw", "raw": json.dumps(body, indent=2),
                           "options": {"raw": {"language": "json"}}}
    if not auth:
        request["auth"] = {"type": "noauth"}
    item = {"name": name, "request": request}
    if events:
        item["event"] = events
    return item


SAVE_TOKENS = script([
    "pm.test('Status 2xx', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));",
    "const data = pm.response.json();",
    "if (data.tokens) {",
    "  pm.collectionVariables.set('access_token', data.tokens.access);",
    "  pm.collectionVariables.set('refresh_token', data.tokens.refresh);",
    "}",
])

collection = {
    "info": {
        "name": "Healthcare Backend API",
        "description": (
            "Run 'Register' first: it creates a test account with a random email and password (see the "
            "collection's Variables tab) and saves the token, which is then sent with every "
            "other request. Creating a patient, doctor or mapping saves its id for the requests below it. "
            "Change base_url under the collection's Variables tab if the server runs elsewhere."
        ),
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    # No credentials are stored in the file: the first request creates a random
    # test account's email and password and keeps them in the collection variables.
    "event": [{"listen": "prerequest", "script": {"type": "text/javascript", "exec": [
        "if (!pm.collectionVariables.get('email')) {",
        "  pm.collectionVariables.set('email', 'user_' + Date.now().toString(36) + '@example.com');",
        "}",
        "if (!pm.collectionVariables.get('password')) {",
        "  const rand = () => Math.random().toString(36).slice(2);",
        "  pm.collectionVariables.set('password', 'Pw!' + rand() + rand());",
        "}",
    ]}}],
    "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{access_token}}", "type": "string"}]},
    "variable": [
        {"key": "base_url", "value": "http://127.0.0.1:8000/api"},
        {"key": "email", "value": ""},
        {"key": "password", "value": ""},
        {"key": "access_token", "value": ""},
        {"key": "refresh_token", "value": ""},
        {"key": "patient_id", "value": ""},
        {"key": "doctor_id", "value": ""},
        {"key": "mapping_id", "value": ""},
    ],
    "item": [
        {
            "name": "1. Authentication",
            "item": [
                req("Register", "POST", "auth/register/",
                    {"name": "Demo User", "email": "{{email}}", "password": "{{password}}"},
                    auth=False,
                    events=script([
                        "pm.test('Registered (201) or already registered (400)', () =>",
                        "  pm.expect(pm.response.code).to.be.oneOf([201, 400]));",
                        "const data = pm.response.json();",
                        "if (data.tokens) {",
                        "  pm.collectionVariables.set('access_token', data.tokens.access);",
                        "  pm.collectionVariables.set('refresh_token', data.tokens.refresh);",
                        "}",
                    ]),
                    description="Returns 400 if the email is already registered; run Login next either way."),
                req("Login", "POST", "auth/login/",
                    {"email": "{{email}}", "password": "{{password}}"},
                    auth=False, events=SAVE_TOKENS),
                req("Refresh access token", "POST", "auth/token/refresh/",
                    {"refresh": "{{refresh_token}}"}, auth=False,
                    events=script([
                        "pm.test('Status 200', () => pm.response.to.have.status(200));",
                        "pm.collectionVariables.set('access_token', pm.response.json().access);",
                    ])),
            ],
        },
        {
            "name": "2. Patients",
            "item": [
                req("Add patient", "POST", "patients/",
                    {"name": "Ravi Kumar", "age": 45, "gender": "male", "phone": "+91 9876543210",
                     "address": "Delhi", "medical_history": "Diabetes"},
                    events=save_id("patient_id")),
                req("List my patients", "GET", "patients/", events=expect(200)),
                req("Get patient", "GET", "patients/{{patient_id}}/", events=expect(200)),
                req("Update patient", "PUT", "patients/{{patient_id}}/",
                    {"name": "Ravi Kumar", "age": 46, "gender": "male", "phone": "+91 9876543210",
                     "address": "New Delhi", "medical_history": "Diabetes, hypertension"},
                    events=expect(200)),
            ],
        },
        {
            "name": "3. Doctors",
            "item": [
                req("Add doctor", "POST", "doctors/",
                    {"name": "Asha Rao", "specialization": "Cardiology", "email": "asha.rao@clinic.com",
                     "phone": "9876543210", "experience_years": 12},
                    events=save_id("doctor_id"),
                    description="Doctor emails must be unique: change the email to add another doctor."),
                req("List all doctors", "GET", "doctors/", events=expect(200)),
                req("Get doctor", "GET", "doctors/{{doctor_id}}/", events=expect(200)),
                req("Update doctor", "PUT", "doctors/{{doctor_id}}/",
                    {"name": "Asha Rao", "specialization": "Cardiology", "email": "asha.rao@clinic.com",
                     "phone": "9876543210", "experience_years": 13},
                    events=expect(200)),
            ],
        },
        {
            "name": "4. Patient-Doctor Mappings",
            "item": [
                req("Assign doctor to patient", "POST", "mappings/",
                    {"patient": "{{patient_id}}", "doctor": "{{doctor_id}}", "notes": "Regular check-up"},
                    events=save_id("mapping_id")),
                req("List all mappings", "GET", "mappings/", events=expect(200)),
                req("Get doctors of a patient", "GET", "mappings/{{patient_id}}/", events=expect(200)),
                req("Remove doctor from patient", "DELETE", "mappings/{{mapping_id}}/", events=expect(200)),
            ],
        },
        {
            "name": "5. Cleanup (delete)",
            "item": [
                req("Delete doctor", "DELETE", "doctors/{{doctor_id}}/", events=expect(204)),
                req("Delete patient", "DELETE", "patients/{{patient_id}}/", events=expect(204)),
            ],
        },
    ],
}

OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps(collection, indent=2), encoding="utf-8")
print(f"Wrote {OUT}")
