"""Synthetic data sources used for a safe, reproducible competition demo."""

def get_alert():
    return {
        "alert_id": "ALT-2048",
        "service": "payments-api",
        "severity": "SEV-2",
        "message": "HTTP 5xx error rate exceeded 15% for 5 minutes",
        "triggered_at": "2026-12-05T14:20:00Z"
    }

def get_logs():
    return [
        {"ts":"14:20:02","level":"ERROR","message":"database pool exhausted: timeout acquiring connection"},
        {"ts":"14:20:04","level":"ERROR","message":"POST /payments returned 500 after 3000ms"},
        {"ts":"14:20:07","level":"WARN","message":"active_db_connections=5 max_db_connections=5"},
        {"ts":"14:20:10","level":"ERROR","message":"connection acquisition timeout"},
        {"ts":"14:20:12","level":"INFO","message":"deployment release=payments-api:v2.8.1 completed"}
    ]

def get_metrics():
    return {
        "window":"last_5_minutes",
        "error_rate_pct": 18.7,
        "baseline_error_rate_pct": 0.4,
        "p95_latency_ms": 3120,
        "baseline_p95_latency_ms": 240,
        "cpu_pct": 42,
        "memory_pct": 61,
        "active_db_connections": 5,
        "db_pool_limit": 5
    }

def get_deployments():
    return [
        {"release":"payments-api:v2.8.1","time":"14:19:30","change":"DB_POOL_SIZE changed from 20 to 5","actor":"synthetic-ci"},
        {"release":"payments-api:v2.8.0","time":"12:05:00","change":"Routine dependency update","actor":"synthetic-ci"}
    ]
