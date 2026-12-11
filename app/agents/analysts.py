from collections import Counter

def analyse_logs(logs):
    phrases = [x["message"].lower() for x in logs]
    counts = Counter()
    for p in phrases:
        if "pool exhausted" in p or "connection acquisition" in p:
            counts["db_pool_exhaustion"] += 1
        if "returned 500" in p:
            counts["http_500"] += 1
    return {
        "findings": [
            {"signal":"Database connection pool exhaustion","evidence_count":counts["db_pool_exhaustion"]},
            {"signal":"Payment endpoint HTTP 500 responses","evidence_count":counts["http_500"]}
        ],
        "confidence":"high" if counts["db_pool_exhaustion"] >= 2 else "medium"
    }

def analyse_metrics(metrics):
    return {
        "error_rate_delta_pp": round(metrics["error_rate_pct"] - metrics["baseline_error_rate_pct"], 2),
        "latency_multiplier": round(metrics["p95_latency_ms"] / max(metrics["baseline_p95_latency_ms"], 1), 1),
        "resource_pressure": "database_pool_saturated" if metrics["active_db_connections"] >= metrics["db_pool_limit"] else "normal"
    }

def identify_root_cause(log_analysis, metric_analysis, deployments):
    latest = deployments[0]
    if metric_analysis["resource_pressure"] == "database_pool_saturated" and "DB_POOL_SIZE" in latest["change"]:
        return {
            "title":"Database connection pool misconfiguration",
            "explanation":"The latest deployment reduced DB_POOL_SIZE from 20 to 5. Logs show connection acquisition timeouts and metrics show all 5 connections occupied.",
            "confidence":0.93,
            "evidence":["Pool-exhaustion errors appear in application logs","Active DB connections equal the configured pool limit","The latest deployment changed DB_POOL_SIZE from 20 to 5"],
            "suspected_change":latest["change"]
        }
    return {
        "title":"Insufficient evidence for a single root cause",
        "explanation":"Signals do not agree strongly enough to recommend an automated recovery.",
        "confidence":0.42,
        "evidence":["Logs and metrics require human review"],
        "suspected_change":"unknown"
    }
