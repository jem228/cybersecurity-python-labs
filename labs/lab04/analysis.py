def extract_record(payload, cve_id):
    """Перевіряє відповідь NVD та витягує запис потрібної CVE."""
    if not isinstance(payload, dict):
        raise TypeError("Відповідь NVD повинна бути словником.")

    vulnerabilities = payload.get("vulnerabilities")

    if not isinstance(vulnerabilities, list):
        raise TypeError("Поле vulnerabilities повинно бути списком.")

    if len(vulnerabilities) > 1:
        raise TypeError("Очікується не більше одного запису CVE.")

    if not vulnerabilities:
        return None

    item = vulnerabilities[0]

    if not isinstance(item, dict):
        raise TypeError("Запис vulnerabilities повинен бути словником.")

    record = item.get("cve")

    if not isinstance(record, dict):
        raise TypeError("Поле cve повинно бути словником.")

    if record.get("id") != cve_id:
        raise TypeError("Ідентифікатор CVE у відповіді не збігається.")

    if "vulnStatus" in record:
        status = record["vulnStatus"]
        if not isinstance(status, str) or not status.strip():
            raise TypeError("Некоректне поле vulnStatus.")

    descriptions = record.get("descriptions", [])

    if not isinstance(descriptions, list):
        raise TypeError("Поле descriptions повинно бути списком.")

    for description in descriptions:
        if not isinstance(description, dict):
            raise TypeError("Опис повинен бути словником.")
        if not isinstance(description.get("lang"), str):
            raise TypeError("Мова опису повинна бути рядком.")
        if not isinstance(description.get("value"), str):
            raise TypeError("Текст опису повинен бути рядком.")

    return record


def build_report(record, cve_id, variant):
    """Формує звіт відповідно до правила варіанта №15."""
    threshold = 8.0
    field = "attackComplexity"
    expected = "HIGH"

    report = {
        "cve_id": cve_id,
        "variant": variant,
        "description": None,
        "vuln_status": None,
        "cvss_version": None,
        "score": None,
        "score_source": None,
        "vector": None,
        "rule": {
            "threshold": threshold,
            "field": field,
            "expected": expected,
            "observed": None,
            "decision": None,
        },
    }

    if record is None:
        report["rule"]["decision"] = "not_found"
        return report

    status = record.get("vulnStatus")
    report["vuln_status"] = status

    descriptions = record.get("descriptions", [])
    for description in descriptions:
        if description.get("lang") == "en" and description.get("value", "").strip():
            report["description"] = description["value"]
            break

    if status == "Rejected":
        report["rule"]["decision"] = "rejected"
        return report

    if not isinstance(status, str):
        report["rule"]["decision"] = "insufficient_data"
        return report

    metrics = record.get("metrics", {})
    if not isinstance(metrics, dict):
        raise TypeError("Поле metrics повинно бути словником.")

    metrics_v31 = metrics.get("cvssMetricV31", [])
    if not isinstance(metrics_v31, list):
        raise TypeError("Поле cvssMetricV31 повинно бути списком.")

    primary = None
    for metric in metrics_v31:
        if not isinstance(metric, dict):
            raise TypeError("CVSS-метрика повинна бути словником.")

        if metric.get("type") == "Primary":
            primary = metric
            break

    if primary is None and metrics_v31:
        primary = metrics_v31[0]

    if primary is None:
        report["rule"]["decision"] = "insufficient_data"
        return report

    cvss_data = primary.get("cvssData")
    if not isinstance(cvss_data, dict):
        raise TypeError("Поле cvssData повинно бути словником.")

    score = cvss_data.get("baseScore")
    observed = cvss_data.get(field)

    if (
        isinstance(score, bool)
        or not isinstance(score, (int, float))
        or not 0 <= score <= 10
    ):
        report["rule"]["decision"] = "insufficient_data"
        return report

    if not isinstance(observed, str):
        report["rule"]["decision"] = "insufficient_data"
        return report

    report["cvss_version"] = cvss_data.get("version")
    report["score"] = score
    report["score_source"] = primary.get("source")
    report["vector"] = cvss_data.get("vectorString")
    report["rule"]["observed"] = observed

    if score >= threshold and observed == expected:
        report["rule"]["decision"] = "review"
    else:
        report["rule"]["decision"] = "other"

    return report
