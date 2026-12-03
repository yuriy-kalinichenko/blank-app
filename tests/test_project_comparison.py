"""Regression coverage for saved-project financial comparison."""


def test_commercial_priority_uses_unrounded_payback(monkeypatch):
    monkeypatch.setenv("JUMBO_CLOUD_DISABLED", "1")

    from streamlit_app import build_project_comparison

    common = {
        "currency": "EUR",
        "rent": 0,
        "annual_sales": 1_000,
        "gross_margin": 100,
        "payroll": 0,
        "utilities": 0,
        "logistics": 0,
        "other_opex": 0,
    }
    projects = {
        "Faster payback": {**common, "area": 100, "capex": 1_040},
        "Higher density": {**common, "area": 1, "capex": 1_049},
    }

    comparison = build_project_comparison(projects)

    # Both values display as 1.0 years, but 1.040 is still faster than 1.049.
    assert comparison["Payback, years"].tolist() == [1.0, 1.0]
    assert comparison["Project"].tolist() == ["Faster payback", "Higher density"]
