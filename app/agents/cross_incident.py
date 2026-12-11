"""Deterministic cross-incident correlation. No LLM/API calls."""
import json
import re
from itertools import combinations
from collections import defaultdict

STOP = {"the","and","for","with","from","into","that","this","was","are","is","due","after",
        "before","during","service","incident","error","errors","root","cause","likely",
        "a","an","of","to","in","on","by","as","or","it","be","at","then","than"}
THRESHOLD = 0.38

def tokens(value):
    if isinstance(value, (list, tuple, set)):
        value = " ".join(map(str, value))
    return {w for w in re.findall(r"[a-z][a-z0-9_]{1,}", str(value or "").lower())
            if w not in STOP and not w.isdigit()}

def report_of(row):
    raw = row.get("report") or row.get("report_json") or {}
    if isinstance(raw, str):
        try: raw = json.loads(raw)
        except (ValueError, TypeError): raw = {}
    return raw if isinstance(raw, dict) else {}

def view(row):
    r = report_of(row)
    alert, diagnosis = r.get("alert") or {}, r.get("diagnosis") or {}
    graph = r.get("evidence_graph") or {}
    nodes = graph.get("nodes") or []
    deployment = " ".join(str(n.get("detail", "")) for n in nodes
                          if str(n.get("type", "")).lower() == "deployment")
    return {
        "id": r.get("incident_id") or row.get("id") or "unknown",
        "service": str(alert.get("service") or row.get("service") or "unknown"),
        "severity": str(alert.get("severity") or row.get("severity") or "unknown"),
        "title": str(diagnosis.get("title") or row.get("root_cause") or "Unknown root cause"),
        "status": r.get("status") or row.get("status") or "UNKNOWN",
        "created_at": r.get("created_at") or row.get("created_at"),
        "reviewed": bool(r.get("approval")),
        "cause": tokens(diagnosis.get("title") or row.get("root_cause")),
        "evidence": tokens((diagnosis.get("evidence") or []) + [diagnosis.get("explanation", "")]),
        "deployment": tokens(deployment),
    }

def jaccard(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0

def compare(a, b):
    service = a["service"].casefold() == b["service"].casefold()
    severity = a["severity"].casefold() == b["severity"].casefold()
    cause = jaccard(a["cause"], b["cause"])
    evidence = jaccard(a["evidence"], b["evidence"])
    deployment = jaccard(a["deployment"], b["deployment"])
    score = (0.25 * service) + 0.40*cause + 0.20*evidence + 0.05*severity + 0.10*deployment
    shared = sorted((a["cause"] & b["cause"]) | (a["evidence"] & b["evidence"]) |
                    (a["deployment"] & b["deployment"]))
    return {"score": round(min(score, 1.0), 3), "service_match": service,
            "cause_similarity": round(cause, 3), "evidence_similarity": round(evidence, 3),
            "deployment_similarity": round(deployment, 3), "shared_signals": shared[:12]}

def correlate_incident(current_report, prior_rows, limit=5):
    current = view({"id": current_report.get("incident_id"),
                    "service": (current_report.get("alert") or {}).get("service"),
                    "severity": (current_report.get("alert") or {}).get("severity"),
                    "root_cause": (current_report.get("diagnosis") or {}).get("title"),
                    "report": current_report})
    matches = []
    for row in prior_rows or []:
        old = view(row)
        if old["id"] == current["id"]: continue
        metrics = compare(current, old)
        semantic = (metrics["cause_similarity"] >= .20 or
                    metrics["evidence_similarity"] >= .12 or
                    metrics["deployment_similarity"] >= .20)
        if metrics["score"] >= THRESHOLD and semantic:
            matches.append({"incident_id": old["id"], "service": old["service"],
                            "severity": old["severity"], "title": old["title"],
                            "status": old["status"], "reviewed": old["reviewed"],
                            "created_at": old["created_at"], **metrics})
    matches.sort(key=lambda x: (x["score"], x["created_at"] or ""), reverse=True)
    matches = matches[:max(0, int(limit))]
    return {"available": True, "method": "deterministic_weighted_similarity",
            "threshold": THRESHOLD, "matches_found": len(matches), "matches": matches,
            "interpretation": ("Similar historical incidents were found. They are investigation "
                               "leads, not proof of a shared cause." if matches else
                               "No historical incident crossed the correlation threshold."),
            "safety_note": "Correlation never authorizes recovery. Existing validation and explicit human approval remain mandatory."}

def build_correlation_overview(rows):
    items = [view(r) for r in (rows or [])]
    pairs, adjacency = [], defaultdict(set)
    for a, b in combinations(items, 2):
        m = compare(a, b)
        semantic = (m["cause_similarity"] >= .20 or m["evidence_similarity"] >= .12 or
                    m["deployment_similarity"] >= .20)
        if m["score"] < THRESHOLD or not semantic: continue
        pairs.append({"incident_a": a["id"], "incident_b": b["id"],
                      "service_a": a["service"], "service_b": b["service"],
                      "score": m["score"], "shared_signals": m["shared_signals"]})
        adjacency[a["id"]].add(b["id"]); adjacency[b["id"]].add(a["id"])
    by_id, seen, patterns = {x["id"]: x for x in items}, set(), []
    for start in adjacency:
        if start in seen: continue
        stack, group = [start], []
        seen.add(start)
        while stack:
            node = stack.pop(); group.append(node)
            for nxt in adjacency[node]:
                if nxt not in seen: seen.add(nxt); stack.append(nxt)
        members = [by_id[x] for x in group if x in by_id]
        if len(members) < 2: continue
        common = set.intersection(*(x["cause"] for x in members)) if members else set()
        group_scores = [p["score"] for p in pairs
                        if p["incident_a"] in group and p["incident_b"] in group]
        patterns.append({"pattern_id": f"PATTERN-{len(patterns)+1:03d}",
                         "label": " / ".join(sorted(common)[:3]) or "Recurring incident similarity",
                         "incident_count": len(members),
                         "services": sorted({x["service"] for x in members}),
                         "incidents": [{"incident_id": x["id"], "service": x["service"],
                                        "title": x["title"], "status": x["status"],
                                        "reviewed": x["reviewed"]} for x in members],
                         "average_similarity": round(sum(group_scores)/len(group_scores), 3)
                                                if group_scores else 0,
                         "shared_signals": sorted(common)[:6]})
    patterns.sort(key=lambda x: (x["incident_count"], x["average_similarity"]), reverse=True)
    pairs.sort(key=lambda x: x["score"], reverse=True)
    return {"total_incidents_analyzed": len(items), "correlated_pairs": len(pairs),
            "recurring_patterns": len(patterns), "patterns": patterns,
            "strongest_pairs": pairs[:10], "method": "deterministic_weighted_similarity",
            "note": "Similarity is a heuristic signal, not a probability or proof of causation."}
