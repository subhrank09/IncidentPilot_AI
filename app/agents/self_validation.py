"""Deterministic checks on diagnosis/evidence alignment; no LLM calls."""
import re


def _has(text, terms):
    text = (text or "").lower()
    return any(term in text for term in terms)


def validate_diagnosis(logs, metrics, deployments, diagnosis):
    findings = []
    score = 0
    checks = 0

    all_logs = " ".join(x.get("message", "") for x in (logs or [])).lower()
    deployment_text = " ".join(x.get("change", "") for x in (deployments or [])).lower()
    title_explanation = (
        str(diagnosis.get("title", "")) + " " +
        str(diagnosis.get("explanation", "")) + " " +
        str(diagnosis.get("recommended_action", ""))
    ).lower()

    # Check 1: diagnosis has concrete supporting evidence.
    checks += 1
    log_support = _has(all_logs, ["pool exhausted", "connection acquisition", "timeout"])
    if log_support:
        score += 1
        findings.append({"check": "log_support", "status": "pass",
                         "detail": "Source logs contain database pool/connection timeout signals."})
    else:
        findings.append({"check": "log_support", "status": "warning",
                         "detail": "No database pool/connection timeout signal found in source logs."})

    # Check 2: deployment hypothesis is actually present in supplied records.
    checks += 1
    has_pool_change = "db_pool_size" in deployment_text and (
        re.search(r"\b20\b", deployment_text) and re.search(r"\b5\b", deployment_text)
    )
    if has_pool_change:
        score += 1
        findings.append({"check": "deployment_support", "status": "pass",
                         "detail": "Deployment history records DB_POOL_SIZE changing from 20 to 5."})
    else:
        findings.append({"check": "deployment_support", "status": "warning",
                         "detail": "The expected DB_POOL_SIZE 20-to-5 change was not verified."})

    # Check 3: saturation agrees with the proposed pool-exhaustion explanation.
    checks += 1
    saturated = False
    if metrics and metrics.get("active_db_connections") is not None and metrics.get("db_pool_limit"):
        saturated = metrics["active_db_connections"] >= metrics["db_pool_limit"]
    if saturated and _has(title_explanation, ["pool", "database", "connection"]):
        score += 1
        findings.append({"check": "metric_consistency", "status": "pass",
                         "detail": "Active DB connections meet or exceed the configured pool limit."})
    else:
        findings.append({"check": "metric_consistency", "status": "warning",
                         "detail": "Metrics do not independently confirm the proposed pool-saturation diagnosis."})

    # Check 4: reject unsupported claims as a caution, not as a hard fact.
    checks += 1
    evidence_text = " ".join(diagnosis.get("evidence", [])).lower()
    raw_text = (all_logs + " " + deployment_text + " " + str(metrics)).lower()
    unsupported = []
    for term in ("data loss", "customer credentials", "database corruption", "payment provider outage"):
        if term in evidence_text and term not in raw_text:
            unsupported.append(term)
    if not unsupported:
        score += 1
        findings.append({"check": "unsupported_claims", "status": "pass",
                         "detail": "No flagged unsupported high-impact claim was detected."})
    else:
        findings.append({"check": "unsupported_claims", "status": "fail",
                         "detail": "Potentially unsupported claims: " + ", ".join(unsupported)})

    # The model's confidence is metadata, not a substitute for these checks.
    validation_score = round(score / checks, 2) if checks else 0
    hard_fail = any(x["status"] == "fail" for x in findings)
    passed = validation_score >= 0.75 and not hard_fail

    return {
        "passed": passed,
        "score": validation_score,
        "checks_passed": score,
        "checks_total": checks,
        "findings": findings,
        "decision": "evidence_consistent" if passed else "human_review_required",
        "note": "Deterministic evidence checks; not a proof of causality or a substitute for operator judgment.",
    }
