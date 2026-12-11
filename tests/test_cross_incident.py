import json
import unittest
from app.agents.cross_incident import correlate_incident, build_correlation_overview

def row(i, service, title, evidence):
    report = {"incident_id": i, "status": "RESOLVED_SIMULATED",
              "alert": {"service": service, "severity": "SEV-2"},
              "diagnosis": {"title": title, "evidence": evidence,
                            "explanation": " ".join(evidence)},
              "approval": {"approved": True}, "evidence_graph": {"nodes": []}}
    return {"id": i, "service": service, "severity": "SEV-2",
            "root_cause": title, "report_json": json.dumps(report)}

class TestCorrelation(unittest.TestCase):
    def test_related_case_matches(self):
        current = {"incident_id":"NEW", "alert":{"service":"payments-api","severity":"SEV-2"},
                   "diagnosis":{"title":"Database connection pool exhaustion",
                                "evidence":["database pool exhausted","connection acquisition timeout"],
                                "explanation":"active database connections reached configured pool limit"}}
        result = correlate_incident(current, [row("OLD","payments-api",
            "Database connection pool exhaustion",
            ["database pool exhausted","connection acquisition timeout",
             "active database connections reached configured pool limit"])])
        self.assertEqual(result["matches_found"], 1)
        self.assertEqual(result["matches"][0]["incident_id"], "OLD")

    def test_service_alone_not_enough(self):
        current = {"incident_id":"NEW", "alert":{"service":"payments-api","severity":"SEV-2"},
                   "diagnosis":{"title":"TLS certificate expiry","evidence":["certificate expired"]}}
        self.assertEqual(correlate_incident(current, [row("OLD","payments-api",
            "Database connection pool exhaustion", ["connection timeout"])] )["matches_found"], 0)

    def test_recurring_pattern(self):
        rows = [row("A","payments-api","Database connection pool exhaustion",
                    ["database pool exhausted","connection timeout"]),
                row("B","checkout-api","Database connection pool exhaustion",
                    ["database pool exhausted","connection timeout"])]
        result = build_correlation_overview(rows)
        self.assertEqual(result["recurring_patterns"], 1)
        self.assertEqual(result["patterns"][0]["incident_count"], 2)

    def test_empty_history(self):
        self.assertEqual(build_correlation_overview([])["recurring_patterns"], 0)

if __name__ == "__main__": unittest.main()
