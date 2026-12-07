import io
import json
import time
from urllib.error import HTTPError, URLError

import pytest

import cloud_storage
from cloud_storage import CloudClient, CloudConfig, CloudError, ConflictError


CONFIG = CloudConfig("https://test.supabase.co", "sb_publishable_test")


def session():
    return {"user_id": "owner-a", "email": "a@example.test", "access_token": "user-token", "refresh_token": "refresh", "expires_at": time.time() + 3600}


def response(value):
    return io.BytesIO(json.dumps(value).encode())


def test_expired_session_refreshes_before_loading_and_keeps_new_tokens(monkeypatch):
    state = session()
    state["expires_at"] = 0
    requests = []
    def request(req, timeout):
        requests.append(req)
        if "grant_type=refresh_token" in req.full_url:
            assert json.loads(req.data) == {"refresh_token": "refresh"}
            return response({"access_token": "new-token", "refresh_token": "new-refresh", "expires_in": 3600, "user": {"id": "owner-a"}})
        assert req.get_header("Authorization") == "Bearer new-token"
        return response([{"projects": {"Kyiv": {"area": 4500}}, "revision": 7}])
    monkeypatch.setattr(cloud_storage, "urlopen", request)
    library, revision = CloudClient(CONFIG, state).load_library()
    assert library["Kyiv"]["area"] == 4500 and revision == 7
    assert state["refresh_token"] == "new-refresh"
    assert len(requests) == 2


@pytest.mark.parametrize("revision", [True, -1, 1.5, "7", None])
def test_invalid_loaded_revision_is_rejected_as_unsupported_cloud_data(monkeypatch, revision):
    def request(req, timeout):
        return response([{"projects": {"Kyiv": {"area": 4500}}, "revision": revision}])

    monkeypatch.setattr(cloud_storage, "urlopen", request)
    with pytest.raises(CloudError, match="unsupported format"):
        CloudClient(CONFIG, session()).load_library()


@pytest.mark.parametrize("revision", [True, -1, 1.5, "7", None])
def test_invalid_save_revision_is_rejected_before_network_write(monkeypatch, revision):
    requests = []
    monkeypatch.setattr(cloud_storage, "urlopen", lambda req, timeout: requests.append(req))

    with pytest.raises(ValueError, match="revision"):
        CloudClient(CONFIG, session()).save_library({"Draft": {}}, revision)

    assert requests == []


@pytest.mark.parametrize("revision", [True, -1, 1.5, "7", None])
def test_invalid_saved_revision_is_not_reused_as_a_lock_token(monkeypatch, revision):
    monkeypatch.setattr(
        cloud_storage,
        "urlopen",
        lambda req, timeout: response([{"revision": revision}]),
    )

    with pytest.raises(CloudError, match="unsupported revision"):
        CloudClient(CONFIG, session()).save_library({"Draft": {}}, 0)


def test_concurrent_write_is_rejected_without_an_upsert(monkeypatch):
    requests = []
    def request(req, timeout):
        requests.append(req)
        assert req.method == "PATCH"
        assert "revision=eq.3" in req.full_url
        return response([])
    monkeypatch.setattr(cloud_storage, "urlopen", request)
    with pytest.raises(ConflictError, match="another session"):
        CloudClient(CONFIG, session()).save_library({"Draft": {}}, 3)
    assert len(requests) == 1


def test_racing_first_save_conflicts_and_never_overwrites(monkeypatch):
    def request(req, timeout):
        assert req.method == "POST"
        raise HTTPError(req.full_url, 409, "conflict", {}, io.BytesIO(b"private details"))
    monkeypatch.setattr(cloud_storage, "urlopen", request)
    with pytest.raises(ConflictError):
        CloudClient(CONFIG, session()).save_library({}, 0)


def test_auth_failure_does_not_expose_server_response(monkeypatch):
    def request(req, timeout):
        raise HTTPError(req.full_url, 400, "account-specific secret", {}, io.BytesIO(b"private details"))
    monkeypatch.setattr(cloud_storage, "urlopen", request)
    with pytest.raises(CloudError) as error:
        CloudClient(CONFIG).sign_in("a@example.test", "private-password")
    assert "private" not in str(error.value)
    assert "Authentication failed" in str(error.value)


def test_guest_cannot_write_and_logout_clears_tokens_even_during_outage(monkeypatch):
    def request(req, timeout):
        raise URLError("offline")
    monkeypatch.setattr(cloud_storage, "urlopen", request)
    with pytest.raises(CloudError, match="Sign in"):
        CloudClient(CONFIG).save_library({}, 0)
    state = session()
    with pytest.raises(CloudError):
        CloudClient(CONFIG, state).sign_out()
    assert state == {}
