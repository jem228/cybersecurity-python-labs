import os

import requests

NVD_API_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"
REQUEST_TIMEOUT = (3.05, 10)


def build_headers():
    """Створює HTTP-заголовки для запиту до NVD API."""
    headers = {"Accept": "application/json"}

    api_key = os.getenv("NVD_API_KEY", "").strip()

    if api_key:
        headers["apiKey"] = api_key

    return headers


def fetch_response(cve_id):
    """Отримує JSON-відповідь NVD API для заданого CVE."""
    try:
        response = requests.get(
            NVD_API_URL,
            params={"cveId": cve_id},
            headers=build_headers(),
            timeout=REQUEST_TIMEOUT,
            allow_redirects=False,
        )

        response.raise_for_status()

        if response.status_code != 200:
            raise RuntimeError(
                f"NVD API повернув неочікуваний статус: {response.status_code}"
            )

        return response.json()

    except requests.exceptions.Timeout as error:
        raise RuntimeError("Перевищено час очікування відповіді NVD API.") from error

    except requests.exceptions.ConnectionError as error:
        raise RuntimeError("Не вдалося підключитися до NVD API.") from error

    except requests.exceptions.HTTPError as error:
        status = (
            error.response.status_code if error.response is not None else "невідомий"
        )
        raise RuntimeError(f"Помилка HTTP-запиту. Статус: {status}") from error

    except requests.exceptions.JSONDecodeError as error:
        raise RuntimeError("NVD API повернув некоректний JSON.") from error

    except requests.exceptions.RequestException as error:
        raise RuntimeError("Сталася помилка під час запиту до NVD API.") from error
