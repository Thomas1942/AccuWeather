"""Shared fixtures for the test suite. No test hits the real API."""

import json
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"

#: A syntactically valid (fake) 32-character API token.
FAKE_TOKEN = "a" * 32

BASE = "https://dataservice.accuweather.com"


def load_fixture(name: str):
    """Load a JSON fixture from tests/fixtures by file name."""
    return json.loads((FIXTURES / name).read_text())


@pytest.fixture
def token() -> str:
    return FAKE_TOKEN


@pytest.fixture
def location_payload():
    return load_fixture("location_city.json")


@pytest.fixture
def geoposition_payload():
    return load_fixture("location_geoposition.json")


@pytest.fixture
def forecast_payload():
    return load_fixture("forecast_5day.json")


@pytest.fixture
def hourly_payload():
    return load_fixture("hourly_12h.json")


@pytest.fixture
def conditions_payload():
    return load_fixture("current_conditions.json")


@pytest.fixture
def alerts_payload():
    return load_fixture("alerts.json")


@pytest.fixture
def indices_payload():
    return load_fixture("indices.json")
