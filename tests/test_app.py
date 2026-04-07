# tests/test_app.py
# These tests are run automatically by Harness CI on every git push.
# If any test fails, Harness marks the build as failed and (optionally) blocks
# the pull request from merging — giving the team instant feedback without
# anyone manually reviewing test results.

import pytest

# We import the Flask app object so we can create a test client.
# The test client simulates HTTP requests without starting a real server,
# which is why tests run fast in CI.
from app import app, _items


@pytest.fixture
def client():
    """
    Pytest fixture that creates a fresh Flask test client for each test.
    Setting TESTING=True tells Flask to propagate exceptions rather than
    returning 500 responses, which makes debugging test failures easier.
    """
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


# ---------------------------------------------------------------------------
# /health endpoint
# ---------------------------------------------------------------------------

def test_health_returns_200(client):
    """Test 1: Health endpoint must always return HTTP 200."""
    response = client.get("/health")
    assert response.status_code == 200


def test_health_returns_status_ok(client):
    """Test 2: Health response body must contain status == 'ok'."""
    response = client.get("/health")
    data = response.get_json()
    assert data["status"] == "ok"


def test_health_returns_version(client):
    """Test 3: Health response body must include a 'version' field."""
    response = client.get("/health")
    data = response.get_json()
    assert "version" in data
    assert data["version"] == "1.0.0"


# ---------------------------------------------------------------------------
# GET /items endpoint
# ---------------------------------------------------------------------------

def test_list_items_returns_200(client):
    """Test 4: Listing items must return HTTP 200."""
    response = client.get("/items")
    assert response.status_code == 200


def test_list_items_has_items_key(client):
    """Test 5: Response must contain an 'items' key with a list value."""
    response = client.get("/items")
    data = response.get_json()
    assert "items" in data
    assert isinstance(data["items"], list)


def test_list_items_count_matches_length(client):
    """Test 6: The 'count' field must equal the actual length of 'items'."""
    response = client.get("/items")
    data = response.get_json()
    assert data["count"] == len(data["items"])


# ---------------------------------------------------------------------------
# GET /items/<id> endpoint
# ---------------------------------------------------------------------------

def test_get_item_valid_id_returns_200(client):
    """Test 7: Requesting an item with a known id must return HTTP 200."""
    response = client.get("/items/1")
    assert response.status_code == 200


def test_get_item_invalid_id_returns_404(client):
    """Test 8: Requesting an item that doesn't exist must return HTTP 404."""
    response = client.get("/items/9999")
    assert response.status_code == 404
    data = response.get_json()
    # The error body must be machine-readable so monitoring tools can parse it.
    assert "error" in data


# ---------------------------------------------------------------------------
# POST /items endpoint
# ---------------------------------------------------------------------------

def test_post_item_returns_201(client):
    """Test 9: Creating a new item with valid JSON must return HTTP 201."""
    response = client.post(
        "/items",
        json={"name": "Metformin", "description": "Diabetes medication"},
    )
    assert response.status_code == 201


def test_post_item_response_includes_id_and_name(client):
    """
    Test 10: The POST response body must include the server-assigned 'id'
    and the 'name' that was sent — confirms the item was actually stored.
    """
    payload = {"name": "Lisinopril"}
    response = client.post("/items", json=payload)
    data = response.get_json()

    assert "id" in data
    assert data["name"] == payload["name"]
