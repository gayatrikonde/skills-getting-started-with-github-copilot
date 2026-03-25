"""
Tests for the High School Management System API.
Uses AAA (Arrange-Act-Assert) pattern.
"""

import copy
from fastapi.testclient import TestClient
import pytest

from src.app import app, activities


@pytest.fixture(autouse=True)
def reset_activities():
    """Arrange: Keep app state isolated between tests."""
    original = copy.deepcopy(activities)
    yield
    activities.clear()
    activities.update(original)


@pytest.fixture
def client():
    """Arrange: create TestClient fixture"""
    return TestClient(app)


def test_get_activities(client):
    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert "Chess Club" in data
    assert "Programming Class" in data


def test_signup_activity_success(client):
    # Arrange
    email = "griffin@mergington.edu"

    # Act
    response = client.post(
        "/activities/Chess Club/signup",
        params={"email": email}
    )

    # Assert
    assert response.status_code == 200
    assert "Signed up" in response.json()["message"]
    assert email in activities["Chess Club"]["participants"]


def test_signup_activity_duplicate(client):
    # Arrange
    duplicate_email = "michael@mergington.edu"  # pre-existing

    # Act
    response = client.post(
        "/activities/Chess Club/signup",
        params={"email": duplicate_email}
    )

    # Assert
    assert response.status_code == 400
    assert "already signed up" in response.json()["detail"]


def test_unregister_participant_success(client):
    # Arrange
    participant_email = "michael@mergington.edu"

    # Act
    response = client.delete(
        "/activities/Chess Club/participants",
        params={"email": participant_email}
    )

    # Assert
    assert response.status_code == 200
    assert "Removed" in response.json()["message"]
    assert participant_email not in activities["Chess Club"]["participants"]


def test_unregister_participant_not_found(client):
    # Arrange
    missing_email = "nobody@mergington.edu"

    # Act
    response = client.delete(
        "/activities/Chess Club/participants",
        params={"email": missing_email}
    )

    # Assert
    assert response.status_code == 404
    assert "Participant not found" in response.json()["detail"]
