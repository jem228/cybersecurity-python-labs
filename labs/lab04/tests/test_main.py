import json

from labs.lab04 import main as main_module

CVE_ID = "CVE-2099-10001"


def make_payload():
    """Створює тестову відповідь NVD."""
    return {
        "vulnerabilities": [
            {
                "cve": {
                    "id": CVE_ID,
                    "vulnStatus": "Analyzed",
                    "descriptions": [
                        {
                            "lang": "en",
                            "value": "Test vulnerability.",
                        }
                    ],
                    "metrics": {
                        "cvssMetricV31": [
                            {
                                "type": "Primary",
                                "source": "nvd@nist.gov",
                                "cvssData": {
                                    "version": "3.1",
                                    "baseScore": 9.8,
                                    "attackComplexity": "HIGH",
                                    "vectorString": "CVSS:3.1/AV:N/AC:H",
                                },
                            }
                        ]
                    },
                }
            }
        ]
    }


def test_main_with_local_json(tmp_path, monkeypatch, capsys):
    """Перевіряє запуск із локальним JSON без HTTP-запиту."""
    json_file = tmp_path / "sample.json"
    json_file.write_text(
        json.dumps(make_payload()),
        encoding="utf-8",
    )

    def fake_fetch_response(cve_id):
        raise AssertionError("HTTP-запит не повинен виконуватися.")

    monkeypatch.setattr(
        main_module,
        "fetch_response",
        fake_fetch_response,
    )

    result = main_module.main(["--cve", CVE_ID, "--input", str(json_file)])

    captured = capsys.readouterr()

    assert result == 0
    assert captured.err == ""

    report = json.loads(captured.out)
    assert report["cve_id"] == CVE_ID
    assert report["variant"] == 15
    assert report["rule"]["decision"] == "review"


def test_main_with_missing_file(tmp_path, capsys):
    """Перевіряє обробку відсутнього JSON-файлу."""
    missing_file = tmp_path / "missing.json"

    result = main_module.main(["--cve", CVE_ID, "--input", str(missing_file)])

    captured = capsys.readouterr()

    assert result == 1
    assert captured.err != ""


def test_main_with_invalid_json(tmp_path, capsys):
    """Перевіряє обробку некоректного JSON."""
    json_file = tmp_path / "invalid.json"
    json_file.write_text("{invalid json}", encoding="utf-8")

    result = main_module.main(["--cve", CVE_ID, "--input", str(json_file)])

    captured = capsys.readouterr()

    assert result == 1
    assert captured.err != ""
