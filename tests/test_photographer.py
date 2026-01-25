import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch

from PhotographerService.main import app, photographers

client = TestClient(app)

# =========================
# MOCK для Azure Queue
# =========================
class FakeQueue:
    def send_message(self, msg):
        pass

# =========================
# Happy path test
# =========================
@patch("PhotographerService.main.QueueClient.from_connection_string")
def test_update_availability_happy_path(mock_queue_client):
    mock_queue_client.return_value = FakeQueue()

    photographer_id = 1
    payload = {"available": False}

    response = client.put(f"/photographers/{photographer_id}/availability", json=payload)

    assert response.status_code == 200

    data = response.json()
    assert data["message"] == "Availability updated"
    assert data["photographer"]["id"] == photographer_id
    assert data["photographer"]["available"] is False

# =========================
# Bad scenario test
# =========================
def test_update_availability_photographer_not_found():
    photographer_id = 99999
    payload = {"available": False}

    response = client.put(f"/photographers/{photographer_id}/availability", json=payload)

    assert response.status_code == 404
    assert response.json()["detail"] == "Photographer not found"
