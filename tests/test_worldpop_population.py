"""Deterministic checks for the population result consumed by the catchment UI."""

import importlib
import io
import json

import pytest


@pytest.fixture(scope="module")
def app():
    return importlib.import_module("streamlit_app")


@pytest.fixture
def fetch_population(app, monkeypatch):
    geometry = {
        "type": "Polygon",
        "coordinates": [[[0, 0], [1, 0], [1, 1], [0, 0]]],
    }

    def fetch(result):
        payloads = iter([
            {"task_id": "synthetic-population"},
            {"status": "success", "result": result},
        ])
        monkeypatch.setattr(
            app.urllib.request,
            "urlopen",
            lambda request, timeout: io.BytesIO(json.dumps(next(payloads)).encode()),
        )
        # Exercise the provider client without sharing cached results across tests.
        return app.worldpop_population_geojson.__wrapped__(geometry)

    return fetch


@pytest.mark.parametrize("value", [None, True, "NaN", "Infinity", -1, "unknown", {}])
def test_invalid_population_is_reported_as_unavailable(fetch_population, value):
    with pytest.raises(RuntimeError, match="total_population"):
        fetch_population({"total_population": value})


@pytest.mark.parametrize("value, expected", [(0, 0.0), (2.75, 2.75), ("12.5", 12.5)])
def test_valid_population_is_numeric_and_renderable(fetch_population, value, expected):
    result = fetch_population({"total_population": value, "area_km2": "2.5", "population_density": 0})
    assert result["total_population"] == expected
    assert f'{result["total_population"]:,.0f}' == f"{expected:,.0f}"
    assert result["area_km2"] == 2.5
    assert result["population_density"] == 0


def test_invalid_optional_metrics_do_not_discard_valid_population(fetch_population):
    result = fetch_population({"total_population": 10, "area_km2": "unknown", "population_density": -4})
    assert result["total_population"] == 10
    assert result["area_km2"] is None
    assert result["population_density"] is None
