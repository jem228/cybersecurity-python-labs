import pytest

from labs.lab04.analysis import build_report, extract_record

CVE_ID = "CVE-2099-10001"
VARIANT = 15


def make_payload(
    score=8.0,
    attack_complexity="HIGH",
    status="Analyzed",
):
    """Створює тестову відповідь NVD."""
    return {
        "vulnerabilities": [
            {
                "cve": {
                    "id": CVE_ID,
                    "vulnStatus": status,
                    "descriptions": [
                        {
                            "lang": "en",
                            "value": "Test vulnerability description.",
                        }
                    ],
                    "metrics": {
                        "cvssMetricV31": [
                            {
                                "type": "Primary",
                                "source": "nvd@nist.gov",
                                "cvssData": {
                                    "version": "3.1",
                                    "baseScore": score,
                                    "attackComplexity": attack_complexity,
                                    "vectorString": "CVSS:3.1/AV:N/AC:H",
                                },
                            }
                        ]
                    },
                }
            }
        ]
    }


def test_extract_record():
    payload = make_payload()

    record = extract_record(payload, CVE_ID)

    assert record["id"] == CVE_ID


def test_extract_record_not_found():
    payload = {"vulnerabilities": []}

    assert extract_record(payload, CVE_ID) is None


@pytest.mark.parametrize(
    ("score", "expected_decision"),
    [
        (7.9, "other"),
        (8.0, "review"),
        (8.1, "review"),
    ],
)
def test_score_threshold(score, expected_decision):
    payload = make_payload(score=score)
    record = extract_record(payload, CVE_ID)

    report = build_report(record, CVE_ID, VARIANT)

    assert report["rule"]["decision"] == expected_decision


def test_wrong_attack_complexity():
    payload = make_payload(
        score=9.8,
        attack_complexity="LOW",
    )
    record = extract_record(payload, CVE_ID)

    report = build_report(record, CVE_ID, VARIANT)

    assert report["rule"]["decision"] == "other"


def test_not_found_decision():
    report = build_report(None, CVE_ID, VARIANT)

    assert report["rule"]["decision"] == "not_found"
    assert report["score"] is None


def test_rejected_decision():
    payload = make_payload(status="Rejected")
    record = extract_record(payload, CVE_ID)

    report = build_report(record, CVE_ID, VARIANT)

    assert report["rule"]["decision"] == "rejected"


def test_missing_status():
    payload = make_payload()
    del payload["vulnerabilities"][0]["cve"]["vulnStatus"]

    record = extract_record(payload, CVE_ID)
    report = build_report(record, CVE_ID, VARIANT)

    assert report["rule"]["decision"] == "insufficient_data"


def test_missing_cvss_metrics():
    payload = make_payload()
    del payload["vulnerabilities"][0]["cve"]["metrics"]

    record = extract_record(payload, CVE_ID)
    report = build_report(record, CVE_ID, VARIANT)

    assert report["rule"]["decision"] == "insufficient_data"


def test_missing_attack_complexity():
    payload = make_payload()
    cvss_data = payload["vulnerabilities"][0]["cve"]["metrics"]["cvssMetricV31"][0][
        "cvssData"
    ]
    del cvss_data["attackComplexity"]

    record = extract_record(payload, CVE_ID)
    report = build_report(record, CVE_ID, VARIANT)

    assert report["rule"]["decision"] == "insufficient_data"


def test_primary_metric_has_priority():
    payload = make_payload(score=7.0)

    metrics = payload["vulnerabilities"][0]["cve"]["metrics"]
    secondary = make_payload(
        score=10.0,
        attack_complexity="HIGH",
    )["vulnerabilities"][0]["cve"]["metrics"]["cvssMetricV31"][0]

    secondary["type"] = "Secondary"
    metrics["cvssMetricV31"].insert(0, secondary)

    record = extract_record(payload, CVE_ID)
    report = build_report(record, CVE_ID, VARIANT)

    assert report["score"] == 7.0
    assert report["rule"]["decision"] == "other"


@pytest.mark.parametrize(
    "payload",
    [
        None,
        [],
        {},
        {"vulnerabilities": None},
        {"vulnerabilities": "invalid"},
        {"vulnerabilities": [{}, {}]},
        {"vulnerabilities": [None]},
        {"vulnerabilities": [{"cve": None}]},
        {"vulnerabilities": [{"cve": {"id": "CVE-2000-1234"}}]},
    ],
)
def test_invalid_payload(payload):
    with pytest.raises(TypeError):
        extract_record(payload, CVE_ID)
