"""Portfolio comparison regressions for decision-stage handling."""

import json
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from test_golden_discovery import app


APP_PATH = Path(__file__).resolve().parents[1] / "streamlit_app.py"


def _project(*, stage, annual_sales, capex=1_000_000):
    return {
        "stage": stage,
        "currency": "EUR",
        "area": 1_000,
        "rent": 5,
        "capex": capex,
        "annual_sales": annual_sales,
        "gross_margin": 50,
        "payroll": 100_000,
        "utilities": 20_000,
        "logistics": 10_000,
        "other_opex": 10_000,
    }


def test_cancelled_project_stays_visible_without_becoming_commercial_priority(app):
    projects = {
        "Cancelled high return": _project(stage="Cancelled", annual_sales=6_000_000),
        "Active candidate": _project(stage="Due diligence", annual_sales=3_000_000),
    }

    comparison = app.build_project_comparison(projects)

    assert comparison["Project"].tolist() == ["Active candidate", "Cancelled high return"]
    assert comparison.loc[0, "Commercial priority"] == 1
    assert pd.isna(comparison.loc[1, "Commercial priority"])


def test_all_cancelled_projects_have_no_commercial_priority(app):
    projects = {
        "Cancelled one": _project(stage="Cancelled", annual_sales=3_000_000),
        "Cancelled two": _project(stage="Cancelled", annual_sales=4_000_000),
    }

    comparison = app.build_project_comparison(projects)

    assert len(comparison) == 2
    assert comparison["Commercial priority"].isna().all()


def test_all_cancelled_portfolio_does_not_show_a_leading_project(tmp_path):
    projects = {
        "Karavan Mall, Kyiv - Base": _project(stage="Cancelled", annual_sales=3_000_000),
        "Cancelled two": _project(stage="Cancelled", annual_sales=4_000_000),
    }
    (tmp_path / "saved_scenarios.json").write_text(json.dumps(projects))

    at = AppTest.from_file(APP_PATH).run(timeout=15)

    assert not at.exception
    assert any("no active commercial priority" in message.value for message in at.info)
    assert not any(metric.label == "Commercial priority #1" for metric in at.metric)
