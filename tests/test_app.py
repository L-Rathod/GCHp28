import copy
from fastapi.testclient import TestClient

from src.app import app, activities

client = TestClient(app)

# keep a pristine version of the activities structure so we can restore it
_original_activities = None

def setup_function(fn):
    """Reset the in-memory activities dict before each test."""
    global _original_activities
    if _original_activities is None:
        # make a deep copy on first use
        _original_activities = copy.deepcopy(activities)

    activities.clear()
    activities.update(copy.deepcopy(_original_activities))


def test_get_activities():
    # Arrange: nothing to prepare beyond setup

    # Act
    resp = client.get("/activities")

    # Assert
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, dict)
    assert "Chess Club" in data
    assert data["Chess Club"]["max_participants"] == 12


def test_signup_success():
    # Arrange
    email = "new@mergington.edu"

    # Act
    resp = client.post("/activities/Chess%20Club/signup?email=new%40mergington.edu")

    # Assert
    assert resp.status_code == 200
    assert "Signed up" in resp.json()["message"]
    assert email in activities["Chess Club"]["participants"]


def test_signup_duplicate():
    # Arrange
    email = "dup@mergington.edu"

    # Act
    resp1 = client.post(f"/activities/Chess%20Club/signup?email={email}")
    resp2 = client.post(f"/activities/Chess%20Club/signup?email={email}")

    # Assert
    assert resp1.status_code == 200
    assert resp2.status_code == 400
    assert "already signed up" in resp2.json()["detail"]


def test_unsubscribe_success():
    # Arrange
    email = "bye@mergington.edu"
    client.post(f"/activities/Chess%20Club/signup?email={email}")

    # Act
    resp = client.delete(f"/activities/Chess%20Club/signup?email={email}")

    # Assert
    assert resp.status_code == 200
    assert "Removed" in resp.json()["message"]
    assert email not in activities["Chess Club"]["participants"]


def test_unsubscribe_not_enrolled():
    # Arrange
    email = "notfound@mergington.edu"

    # Act
    resp = client.delete(f"/activities/Chess%20Club/signup?email={email}")

    # Assert
    assert resp.status_code == 404
    assert "not enrolled" in resp.json()["detail"]


def test_invalid_activity():
    # Arrange/Act: try both endpoints
    resp = client.post("/activities/Nope/signup?email=test@x.com")
    resp2 = client.delete("/activities/Nope/signup?email=test@x.com")

    # Assert
    assert resp.status_code == 404
    assert resp2.status_code == 404
