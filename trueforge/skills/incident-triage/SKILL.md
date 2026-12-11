---
name: incident-triage
description: Evidence-led triage of synthetic service incidents with approval-gated recovery.
---

# Incident triage procedure
1. Establish service, severity, alert window and user impact.
2. Inspect logs, metrics and deployment history independently.
3. Correlate timestamps; do not infer causality from one signal.
4. State a root-cause hypothesis with confidence and supporting evidence.
5. Validate the proposed action against the demo allow-list.
6. Stop before any write action and request human approval.
7. After approval, execute only the explicitly approved simulated action.
8. Produce a report with evidence, decision, outcome and residual risk.
