import json
import uuid
from datetime import datetime, timezone

from . import db, data_sources
from .agents.analysts import analyse_logs, analyse_metrics, identify_root_cause
from .agents.llm_reasoner import analyse_incident_with_llm, LLMAnalysisError
from .agents.evidence_graph import build_evidence_graph
from .agents.self_validation import validate_diagnosis
from .agents.what_if_simulator import simulate_recovery
from .safety import validate_recovery_plan, execute_simulated_action

MIN_CONFIDENCE_FOR_PROPOSED_ACTION = 0.70
KNOWN_PREVIOUS_RELEASE = "payments-api:v2.8.0"


def _incident_memory_features(alert, logs, metrics, deployments, diagnosis=None):
    """Create compact, deterministic features from current incident evidence."""
    symptoms = set()
    log_text = " ".join(str(item.get("message", "")) for item in (logs or [])).lower()
    deployment_text = " ".join(str(item.get("change", "")) for item in (deployments or [])).lower()
    if any(term in log_text for term in ("pool exhausted", "connection acquisition", "db_pool_size")):
        symptoms.add("db_pool_exhaustion")
    if "returned 500" in log_text or "http 500" in log_text or float(metrics.get("error_rate_pct", 0) or 0) > float(metrics.get("baseline_error_rate_pct", 0) or 0):
        symptoms.add("http_5xx_errors")
    if "timeout" in log_text:
        symptoms.add("connection_timeout")
    if float(metrics.get("p95_latency_ms", 0) or 0) > float(metrics.get("baseline_p95_latency_ms", 0) or 0):
        symptoms.add("elevated_latency")
    if metrics.get("active_db_connections") is not None and metrics.get("db_pool_limit") is not None and metrics["active_db_connections"] >= metrics["db_pool_limit"]:
        symptoms.add("db_pool_saturated")
    if "db_pool_size" in deployment_text:
        symptoms.add("database_pool_config_change")
    if diagnosis and diagnosis.get("title"):
        symptoms.update("cause:" + token for token in diagnosis["title"].lower().replace("/", " ").replace("-", " ").split() if len(token) > 3)
    deployment_signature = " ".join(item.get("change", "") for item in (deployments or []))
    return {
        "service": alert.get("service", ""),
        "symptoms": sorted(symptoms),
        "deployment_signature": deployment_signature,
        "severity": alert.get("severity", ""),
    }


def _memory_prompt_context(matches):
    return [{
        "incident_id": item.get("incident_id"),
        "service": item.get("service"),
        "root_cause": item.get("root_cause"),
        "resolution": item.get("resolution"),
        "outcome": item.get("outcome"),
        "approved": item.get("approved"),
        "similarity_percent": item.get("similarity_percent"),
        "symptoms": item.get("symptoms", []),
    } for item in matches]


def run_investigation():
    alert = data_sources.get_alert()
    logs = data_sources.get_logs()
    metrics = data_sources.get_metrics()
    deployments = data_sources.get_deployments()

    log_result = analyse_logs(logs)
    metric_result = analyse_metrics(metrics)

    # Retrieve memory before diagnosis so the model can consider prior context.
    initial_features = _incident_memory_features(alert, logs, metrics, deployments)
    initial_memory_matches = db.search_similar_memory(
        service=alert.get("service", ""),
        symptoms=initial_features["symptoms"],
        deployment_signature=initial_features["deployment_signature"],
        limit=3,
    )
    memory_context = _memory_prompt_context(initial_memory_matches)

    try:
        diagnosis = analyse_incident_with_llm(logs, metrics, deployments, memory_context=memory_context)
        analysis_mode = "llm"
    except LLMAnalysisError as exc:
        diagnosis = identify_root_cause(log_result, metric_result, deployments)
        diagnosis.update({
            "recommended_action": "investigate_only",
            "requires_human_approval": True,
            "missing_evidence": ["LLM analysis unavailable; deterministic fallback used."],
            "analysis_provider": "deterministic_fallback",
            "analysis_error": str(exc),
            "confidence": float(diagnosis.get("confidence", 0.0) or 0.0),
        })
        analysis_mode = "deterministic_fallback"

    evidence_graph = build_evidence_graph(alert, logs, metrics, deployments, diagnosis)
    self_validation = validate_diagnosis(logs, metrics, deployments, diagnosis)

    fingerprint = f'{alert["service"]}:{diagnosis["title"]}'
    memory_features = _incident_memory_features(alert, logs, metrics, deployments, diagnosis)
    memory_matches = db.search_similar_memory(
        service=alert.get("service", ""),
        symptoms=memory_features["symptoms"],
        root_cause=diagnosis.get("title", ""),
        deployment_signature=memory_features["deployment_signature"],
        limit=3,
    )
    confidence = float(diagnosis.get("confidence", 0.0) or 0.0)

    plan = None
    plan_validation = {"valid": False, "reason": "No recovery action proposed."}
    if (
        analysis_mode == "llm"
        and self_validation["passed"]
        and confidence >= MIN_CONFIDENCE_FOR_PROPOSED_ACTION
        and diagnosis.get("recommended_action") == "rollback_to_previous_release"
    ):
        plan = {
            "action": "rollback_to_previous_release",
            "target_release": KNOWN_PREVIOUS_RELEASE,
            "reason": "LLM recommendation passed evidence checks; target is restricted to the known synthetic previous release.",
        }
        plan_validation = validate_recovery_plan(plan)

    # Simulate only after the proposed plan passes all existing gates.
    recovery_simulation = simulate_recovery(
        alert, metrics, deployments, diagnosis,
        plan if plan and plan_validation.get("valid") else None,
        self_validation,
    )

    can_request_approval = bool(
        plan
        and plan_validation.get("valid")
        and recovery_simulation.get("available")
        and recovery_simulation.get("status") == "SCENARIO_READY"
    )
    status = "AWAITING_HUMAN_APPROVAL" if can_request_approval else "NEEDS_HUMAN_REVIEW"

    incident_id = "INC-" + uuid.uuid4().hex[:8].upper()
    created_at = datetime.now(timezone.utc).isoformat()
    report_summary = (
        f'{diagnosis["title"]}. '
        + (
            f'What-if scenario prepared for {plan["target_release"]}; awaiting human approval.'
            if can_request_approval
            else "Recovery was not authorised; human review is required."
        )
    )

    steps = [
        {"step": 1, "name": "Alert intake", "status": "complete",
         "detail": f'{alert["severity"]} alert received for {alert["service"]}.'},
        {"step": 2, "name": "Log analysis", "status": "complete",
         "detail": f'{len(logs)} source log entries inspected.'},
        {"step": 3, "name": "Adaptive incident memory", "status": "complete",
         "detail": f'{len(memory_matches)} similar reviewed incident(s) retrieved; historical outcomes are context, not proof.'},
        {"step": 4, "name": "Metrics analysis", "status": "complete",
         "detail": f'Error rate {metrics["error_rate_pct"]}% vs baseline {metrics["baseline_error_rate_pct"]}%.'},
        {"step": 5, "name": "Deployment correlation", "status": "complete",
         "detail": deployments[0]["change"] if deployments else "No deployment records supplied."},
        {"step": 6, "name": "Root-cause diagnosis", "status": "complete",
         "detail": diagnosis["title"]},
        {"step": 7, "name": "Self-validation",
         "status": "complete" if self_validation["passed"] else "warning",
         "detail": f'{self_validation["checks_passed"]}/{self_validation["checks_total"]} evidence checks passed.'},
        {"step": 8, "name": "What-if recovery simulation",
         "status": "complete" if recovery_simulation.get("available") else "blocked",
         "detail": recovery_simulation.get("interpretation") or recovery_simulation.get("reason", "Simulation unavailable.")},
        {"step": 9, "name": "Recovery validation",
         "status": "complete" if plan_validation.get("valid") else "blocked",
         "detail": plan_validation["reason"]},
        {"step": 10, "name": "Human checkpoint",
         "status": "waiting" if can_request_approval else "escalated",
         "detail": "Review scenario and approve before simulated action."
                   if can_request_approval else "No action authorised; human review required."},
    ]

    report = {
        "incident_id": incident_id,
        "alert": alert,
        "status": status,
        "analysis_mode": analysis_mode,
        "investigation_steps": steps,
        "log_analysis": log_result,
        "metric_analysis": metric_result,
        "diagnosis": diagnosis,
        "evidence_graph": evidence_graph,
        "self_validation": self_validation,
        "recovery_simulation": recovery_simulation,
        "memory_matches": memory_matches,
        "memory_summary": {
            "matches_found": len(memory_matches),
            "retrieval_method": "weighted_deterministic_similarity",
            "features_used": ["service", "symptoms", "root_cause", "deployment_signature"],
            "historical_context_only": True,
        },
        "memory_features": memory_features,
        "recovery_plan": plan,
        "plan_validation": plan_validation,
        "approval": None,
        "execution": None,
        "created_at": created_at,
        "report_summary": report_summary,
        "safety": {
            "minimum_confidence_for_proposed_action": MIN_CONFIDENCE_FOR_PROPOSED_ACTION,
            "self_validation_required": True,
            "what_if_simulation_required": True,
            "write_actions_require_human_approval": True,
            "execution_environment": "synthetic_demo_only",
        },
    }

    row = {
        "id": incident_id,
        "created_at": created_at,
        "status": status,
        "severity": alert["severity"],
        "service": alert["service"],
        "summary": report_summary,
        "root_cause": diagnosis["title"],
        "report_json": json.dumps(report),
    }
    db.save_incident(row)
    return report


def decide(incident_id, approved, reviewer="Demo Operator"):
    row = db.get_incident(incident_id)
    if not row:
        return None

    report = json.loads(row["report_json"])
    if report["status"] != "AWAITING_HUMAN_APPROVAL":
        return report

    # Re-check every gate at the moment of approval.
    if (
        not report.get("recovery_plan")
        or not report.get("plan_validation", {}).get("valid")
        or not report.get("self_validation", {}).get("passed")
        or not report.get("recovery_simulation", {}).get("available")
        or report.get("recovery_simulation", {}).get("status") != "SCENARIO_READY"
        or report.get("analysis_mode") != "llm"
    ):
        return report

    report["approval"] = {
        "approved": bool(approved),
        "reviewer": reviewer,
        "at": datetime.now(timezone.utc).isoformat(),
    }

    if approved:
        report["execution"] = execute_simulated_action(report["recovery_plan"])
        report["status"] = "RESOLVED_SIMULATED"
        resolution = f'Simulated rollback to {report["recovery_plan"]["target_release"]}'
    else:
        report["status"] = "REJECTED_BY_HUMAN"
        report["execution"] = {
            "executed": False,
            "reason": "Human reviewer denied the proposed action.",
        }
        resolution = "Proposed recovery action rejected by human reviewer; no action executed."

    features = report.get("memory_features") or _incident_memory_features(
        report.get("alert", {}), [], {}, [], report.get("diagnosis", {})
    )
    db.remember(
        incident_id,
        f'{report["alert"].get("service", "unknown")}:{report["diagnosis"].get("title", "unknown")}',
        report["diagnosis"].get("title", "Unknown root cause"),
        resolution,
        service=report["alert"].get("service", ""),
        symptoms=features.get("symptoms", []),
        features=features,
        outcome=report["status"],
        approved=bool(approved),
        reviewer=reviewer,
    )
    report["memory_recorded"] = True
    report["memory_outcome"] = report["status"]

    row.update({"status": report["status"], "report_json": json.dumps(report)})
    db.save_incident(row)
    return report
