"""Build a traceable evidence graph from incident source data.

This module is deterministic and makes no LLM/API calls.
"""
from datetime import datetime, timezone


def _node(node_id, kind, label, detail, source):
    return {
        "id": node_id,
        "type": kind,
        "label": label,
        "detail": detail,
        "source": source,
    }


def build_evidence_graph(alert, logs, metrics, deployments, diagnosis):
    nodes = [
        _node("alert-1", "alert", alert.get("message", "Incident alert"),
              f'{alert.get("severity", "unknown")} · {alert.get("service", "unknown")}',
              "alert source"),
    ]
    edges = []

    # Deployment facts
    for i, deployment in enumerate(deployments or []):
        nid = f"deployment-{i+1}"
        change = deployment.get("change", "Deployment change not specified")
        nodes.append(_node(nid, "deployment", deployment.get("release", f"deployment {i+1}"),
                           change, "deployment history"))
        if i == 0:
            edges.append({"source": nid, "target": "alert-1",
                          "relation": "occurred in incident window; temporal association, not proof of causation"})

    # Log facts: preserve original message and source index
    for i, log in enumerate(logs or []):
        nid = f"log-{i+1}"
        msg = log.get("message", str(log))
        nodes.append(_node(nid, "log", f'{log.get("level", "LOG")} · {log.get("ts", "time unknown")}',
                           msg, f"application log #{i+1}"))
        low = msg.lower()
        if any(term in low for term in ("pool", "connection", "timeout", "500")):
            edges.append({"source": nid, "target": "alert-1", "relation": "supports incident symptom"})

    # Metric facts
    metric_specs = [
        ("error_rate_pct", "HTTP error rate", "%", "baseline_error_rate_pct"),
        ("p95_latency_ms", "p95 latency", "ms", "baseline_p95_latency_ms"),
        ("active_db_connections", "Active DB connections", "", "db_pool_limit"),
        ("cpu_pct", "CPU utilisation", "%", None),
        ("memory_pct", "Memory utilisation", "%", None),
    ]
    for key, label, unit, comparison_key in metric_specs:
        if key not in (metrics or {}):
            continue
        value = metrics[key]
        comparison = metrics.get(comparison_key) if comparison_key else None
        detail = f"{value}{unit}"
        if comparison is not None:
            detail += f" · comparison {comparison}{unit}"
        nid = f"metric-{key}"
        nodes.append(_node(nid, "metric", label, detail, "service metrics"))
        edges.append({"source": nid, "target": "alert-1", "relation": "measured during incident"})

    # Diagnosis claim is explicitly a hypothesis, not an observed fact.
    title = diagnosis.get("title", "Unspecified diagnosis")
    nodes.append(_node("claim-root-cause", "hypothesis", title,
                       diagnosis.get("explanation", ""), "LLM diagnosis"))
    for node in nodes:
        if node["type"] in {"log", "metric", "deployment"}:
            edges.append({"source": node["id"], "target": "claim-root-cause",
                          "relation": "evidence considered; relevance must be validated"})

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "nodes": nodes,
        "edges": edges,
        "legend": {
            "alert": "triggering event",
            "log": "observed application event",
            "metric": "measured service signal",
            "deployment": "change record",
            "hypothesis": "model-generated interpretation, not ground truth",
        },
    }
