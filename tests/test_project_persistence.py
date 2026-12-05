"""Project persistence regressions that must survive a fresh app session."""

from pathlib import Path
import json

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "streamlit_app.py"


def test_explicitly_empty_local_library_stays_empty_after_restart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("saved_scenarios.json").write_text("{}", encoding="utf-8")

    at = AppTest.from_file(APP_PATH, default_timeout=15).run()

    assert not at.exception
    assert at.session_state["project_library"] == {}


def test_saved_library_does_not_reseed_a_deleted_sample_project(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("saved_scenarios.json").write_text(
        json.dumps({"User project": {"location": "Kyiv", "schema_version": 2}}),
        encoding="utf-8",
    )

    at = AppTest.from_file(APP_PATH, default_timeout=15).run()

    assert not at.exception
    assert set(at.session_state["project_library"]) == {"User project"}

