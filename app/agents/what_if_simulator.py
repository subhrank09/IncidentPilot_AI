"""Deterministic what-if recovery simulator.

No LLM calls and no infrastructure changes. Estimates are scenario calculations
from supplied synthetic metrics and deployment records, not predictions.
"""
from copy import deepcopy


def _num(data, key):
    value = (data or {}).get(key)
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def simulate_recovery(alert, metrics, deployments, diagnosis, recovery_plan,
                      self_validation):
    if not recovery_plan:
        return {
            "available": False,
            "status": "NOT_SIMULATED",
            "reason": "No recovery plan was proposed.",
            "assumptions": [],
            "scenarios": [],
            "risk_flags": ["No action can be evaluated."],
            "requires_human_approval": True,
        }

    if not self_validation or not self_validation.get("passed"):
        return {
            "available": False,
            "status": "BLOCKED",
            "reason": "Evidence self-validation did not pass.",
            "assumptions": [],
            "scenarios": [],
            "risk_flags": ["Do not use an unvalidated diagnosis to justify recovery."],
            "requires_human_approval": True,
        }

    action = recovery_plan.get("action")
    if action != "rollback_to_previous_release":
        return {
            "available": False,
            "status": "UNSUPPORTED_ACTION",
            "reason": f"What-if simulator does not support action: {action}",
            "assumptions": [],
            "scenarios": [],
            "risk_flags": ["Manual engineering review required."],
            "requires_human_approval": True,
        }

    current_error = _num(metrics, "error_rate_pct")
    baseline_error = _num(metrics, "baseline_error_rate_pct")
    current_pool = _num(metrics, "db_pool_limit")
    active_connections = _num(metrics, "active_db_connections")
    current_latency = _num(metrics, "p95_latency_ms")
    baseline_latency = _num(metrics, "baseline_p95_latency_ms")

    deployment_text = " ".join(
        str(item.get("change", "")) for item in (deployments or [])
    ).lower()
    has_pool_reduction = (
        "db_pool_size" in deployment_text
        and "20" in deployment_text
        and "5" in deployment_text
    )

    if not has_pool_reduction or baseline_error is None:
        return {
            "available": False,
            "status": "INSUFFICIENT_DATA",
            "reason": "Required deployment change or baseline error-rate evidence is missing.",
            "assumptions": [],
            "scenarios": [],
            "risk_flags": ["No quantitative recovery scenario generated from incomplete evidence."],
            "requires_human_approval": True,
        }

    # Only use a prior pool limit when the deployment evidence explicitly says 20 -> 5.
    restored_pool = 20.0
    assumptions = [
        "The rollback restores the previous synthetic release and its DB_POOL_SIZE of 20.",
        "The observed baseline error rate is used as a reference scenario, not a guaranteed outcome.",
        "The simulation does not model request volume, connection churn, downstream failures or rollback side effects.",
        "No production service is contacted or modified.",
    ]

    scenario_metrics = {
        "error_rate_pct": baseline_error,
        "db_pool_limit": restored_pool,
    }
    if baseline_latency is not None:
        scenario_metrics["p95_latency_ms"] = baseline_latency
    if active_connections is not None:
        scenario_metrics["active_db_connections"] = active_connections

    improvements = []
    if current_error is not None and current_error > 0:
        improvements.append({
            "metric": "HTTP error rate",
            "current": current_error,
            "scenario": baseline_error,
            "unit": "%",
            "change_pct": round((current_error - baseline_error) / current_error * 100, 1),
            "interpretation": "Returns to the observed baseline in this optimistic reference scenario.",
        })
    if current_pool is not None:
        improvements.append({
            "metric": "Configured DB pool limit",
            "current": current_pool,
            "scenario": restored_pool,
            "unit": "connections",
            "change_pct": round((restored_pool - current_pool) / current_pool * 100, 1) if current_pool else None,
            "interpretation": "Configuration capacity restored; actual active connections are not predicted.",
        })
    if current_latency is not None and baseline_latency is not None:
        improvements.append({
            "metric": "p95 latency",
            "current": current_latency,
            "scenario": baseline_latency,
            "unit": "ms",
            "change_pct": round((current_latency - baseline_latency) / current_latency * 100, 1) if current_latency else None,
            "interpretation": "Uses historical baseline as a reference only.",
        })

    risk_flags = [
        "Rollback may not resolve errors if another concurrent cause exists.",
        "A larger connection pool can increase database load; verify database capacity before any real change.",
        "The simulation cannot establish causality or guarantee that baseline performance will return.",
    ]
    if active_connections is not None and active_connections >= restored_pool:
        risk_flags.append("Observed active connections meet or exceed the proposed restored pool limit.")
    confidence = float(diagnosis.get("confidence", 0) or 0)

    return {
        "available": True,
        "status": "SCENARIO_READY",
        "action": action,
        "target_release": recovery_plan.get("target_release"),
        "confidence_context": confidence,
        "current_state": {
            "error_rate_pct": current_error,
            "db_pool_limit": current_pool,
            "active_db_connections": active_connections,
            "p95_latency_ms": current_latency,
        },
        "scenario_state": scenario_metrics,
        "comparisons": improvements,
        "assumptions": assumptions,
        "risk_flags": risk_flags,
        "interpretation": (
            "This is an optimistic baseline-restoration scenario conditional on the rollback "
            "hypothesis being correct. It is not a forecast or proof of recovery."
        ),
        "requires_human_approval": True,
        "execution": "NOT_EXECUTED",
        "environment": "synthetic_demo_only",
    }
