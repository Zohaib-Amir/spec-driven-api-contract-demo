"""Contract tests: the generated FastAPI app, with its implementation, must match spec.yaml."""
import json
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient
from jsonschema import Draft7Validator

from server import app  # must come first: puts the generated package on sys.path
import tasks_impl

ROOT = Path(__file__).resolve().parents[2]
SPEC = yaml.safe_load((ROOT / "spec.yaml").read_text(encoding="utf-8"))
FIXTURE = json.loads((ROOT / "fixtures" / "tasks.simulated.json").read_text(encoding="utf-8"))
HTTP_METHODS = {"get", "put", "post", "patch", "delete"}


@pytest.fixture
def client():
    tasks_impl.reset()
    return TestClient(app)


def validate(instance, schema):
    """Validate against a spec schema; '#/components/...' refs resolve into the spec."""
    Draft7Validator({**schema, "components": SPEC["components"]}).validate(instance)


def assert_follows_spec(response, method, path):
    documented = SPEC["paths"][path][method]["responses"]
    code = str(response.status_code)
    assert code in documented, (
        f"{method.upper()} {path} returned {code}, spec.yaml documents {sorted(documented)}"
    )
    validate(response.json(), documented[code]["content"]["application/json"]["schema"])


def operations(openapi_doc):
    return {
        (method.upper(), path)
        for path, item in openapi_doc["paths"].items()
        for method in item
        if method in HTTP_METHODS
    }


def test_app_serves_exactly_the_operations_in_the_spec():
    # app.openapi() is FastAPI's description of the routes it actually serves.
    assert operations(app.openapi()) == operations(SPEC)


@pytest.mark.parametrize(
    "method, url, body, path, expected",
    [
        ("get", "/tasks", None, "/tasks", 200),
        ("get", "/tasks?status=done", None, "/tasks", 200),
        ("post", "/tasks", {"title": "Add contract tests"}, "/tasks", 201),
        ("get", "/tasks/1", None, "/tasks/{taskId}", 200),
        ("get", "/tasks/999", None, "/tasks/{taskId}", 404),
    ],
)
def test_response_matches_spec(client, method, url, body, path, expected):
    response = client.request(method, url, json=body)
    assert_follows_spec(response, method, path)
    assert response.status_code == expected


def test_status_filter_and_create_round_trip(client):
    assert {t["status"] for t in client.get("/tasks?status=done").json()} == {"done"}

    created = client.post("/tasks", json={"title": "Write the README"}).json()
    assert created["status"] == "todo"
    assert client.get(f"/tasks/{created['id']}").json() == created


@pytest.mark.parametrize(
    "method, url, body",
    [
        ("post", "/tasks", {"title": ""}),  # minLength: 1
        ("post", "/tasks", {"title": "x", "status": "archived"}),  # not in enum
        ("post", "/tasks", {"status": "todo"}),  # title is required
        ("get", "/tasks?status=archived", None),
        ("get", "/tasks/0", None),  # minimum: 1
    ],
)
def test_generated_models_reject_what_the_spec_forbids(client, method, url, body):
    assert client.request(method, url, json=body).status_code == 422


def test_simulated_fixture_matches_spec():
    # The frontend mock server serves this same file, so it must be a valid Task list.
    validate(FIXTURE["tasks"], {"type": "array", "items": {"$ref": "#/components/schemas/Task"}})
