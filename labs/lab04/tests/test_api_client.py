import pytest
import requests

from labs.lab04 import api_client

CVE_ID = "CVE-2099-10001"


def test_build_headers_without_api_key(monkeypatch):
    monkeypatch.delenv("NVD_API_KEY", raising=False)

    headers = api_client.build_headers()

    assert headers == {"Accept": "application/json"}


def test_build_headers_with_api_key(monkeypatch):
    monkeypatch.setenv("NVD_API_KEY", "test-api-key")

    headers = api_client.build_headers()

    assert headers["Accept"] == "application/json"
    assert headers["apiKey"] == "test-api-key"


def test_fetch_response_success(monkeypatch):
    expected_data = {"vulnerabilities": []}

    class MockResponse:
        status_code = 200

        def raise_for_status(self):
            pass

        def json(self):
            return expected_data

    def mock_get(url, **kwargs):
        assert url == api_client.NVD_API_URL
        assert kwargs["params"] == {"cveId": CVE_ID}
        assert kwargs["timeout"] == api_client.REQUEST_TIMEOUT
        assert kwargs["allow_redirects"] is False
        return MockResponse()

    monkeypatch.setattr(api_client.requests, "get", mock_get)

    result = api_client.fetch_response(CVE_ID)

    assert result == expected_data


def test_fetch_response_timeout(monkeypatch):
    def mock_get(*args, **kwargs):
        raise requests.exceptions.Timeout()

    monkeypatch.setattr(api_client.requests, "get", mock_get)

    with pytest.raises(RuntimeError, match="час очікування"):
        api_client.fetch_response(CVE_ID)


def test_fetch_response_connection_error(monkeypatch):
    def mock_get(*args, **kwargs):
        raise requests.exceptions.ConnectionError()

    monkeypatch.setattr(api_client.requests, "get", mock_get)

    with pytest.raises(RuntimeError, match="підключитися"):
        api_client.fetch_response(CVE_ID)


def test_fetch_response_http_error(monkeypatch):
    response = requests.Response()
    response.status_code = 500

    def mock_get(*args, **kwargs):
        return response

    monkeypatch.setattr(api_client.requests, "get", mock_get)

    with pytest.raises(RuntimeError, match="HTTP-запиту"):
        api_client.fetch_response(CVE_ID)


def test_fetch_response_invalid_json(monkeypatch):
    class MockResponse:
        status_code = 200

        def raise_for_status(self):
            pass

        def json(self):
            raise requests.exceptions.JSONDecodeError("Invalid JSON", "", 0)

    def mock_get(*args, **kwargs):
        return MockResponse()

    monkeypatch.setattr(api_client.requests, "get", mock_get)

    with pytest.raises(RuntimeError, match="некоректний JSON"):
        api_client.fetch_response(CVE_ID)
