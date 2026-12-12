# IncidentPilot AI 🚀

### Agentic AI-Powered Incident Investigation, Root Cause Analysis & Recovery Intelligence

**Code Relay 5.0 \| Agentic AI × TrueFoundry Track**

```{=html}
<p align="center">
```
`<a href="https://incidentpilot-ai-l1f7.onrender.com/">`{=html}`<strong>`{=html}🚀
Live Demo`</strong>`{=html}`</a>`{=html}  • 
`<a href="https://github.com/subhrank09/IncidentPilot_AI">`{=html}`<strong>`{=html}💻
GitHub Repository`</strong>`{=html}`</a>`{=html}
```{=html}
</p>
```
**Live Application:** https://incidentpilot-ai-l1f7.onrender.com/\
**Source Code:** https://github.com/subhrank09/IncidentPilot_AI

IncidentPilot AI is an AI-powered incident operations platform designed
to transform noisy production alerts into evidence-backed investigations
and actionable recovery plans.

It investigates incidents by correlating application logs, service
metrics, deployment history, and historical incidents. It identifies
likely root causes, validates supporting evidence, simulates possible
recovery scenarios, and pauses for human approval before any proposed
recovery action.

The platform combines AI-assisted reasoning, structured evidence
analysis, adaptive incident memory, and human-in-the-loop
decision-making to improve incident response workflows.

> **Important:** This project currently operates as a synthetic
> demonstration environment. It does not connect to or modify real
> production infrastructure. Recovery actions are simulated and require
> human review.

------------------------------------------------------------------------

## 📌 Table of Contents

1.  Live Demo
2.  Project Overview
3.  Problem Statement
4.  Proposed Solution
5.  Key Features
6.  Five Core Intelligence Modules
7.  System Architecture
8.  Technology Stack
9.  Project Structure
10. Installation and Setup
11. Environment Configuration
12. Running the Application
13. API Documentation
14. MCP Integration
15. Testing
16. Incident Investigation Workflow
17. Human-in-the-Loop Safety
18. Example Demonstration
19. Future Enhancements
20. Limitations
21. Contributors and Acknowledgements

------------------------------------------------------------------------

## 1. Live Demo

Try the deployed application:

**[🚀 Open IncidentPilot AI --- Live
Demo](https://incidentpilot-ai-l1f7.onrender.com/)**

The live deployment showcases the synthetic incident investigation
workflow, evidence-backed diagnosis, validation, recovery simulation,
human review, adaptive incident memory, and cross-incident correlation.

> **Demo environment:** The application uses synthetic incident data. It
> is not connected to production infrastructure, and recovery actions
> are simulated rather than executed.

## 2. Project Overview

IncidentPilot AI acts as an intelligent incident investigation assistant
for modern software infrastructure.

Traditional incident management systems primarily alert engineers when
something goes wrong. Engineers must then manually inspect logs, compare
metrics, investigate deployments, identify recurring failures, and
determine the appropriate recovery action.

IncidentPilot AI streamlines this process through an integrated
investigation pipeline.

### Main objectives

-   Reduce manual incident investigation effort.
-   Identify likely root causes using multiple evidence sources.
-   Connect related evidence through an Evidence Graph.
-   Learn from historical incident patterns.
-   Validate AI-generated diagnoses against available evidence.
-   Simulate recovery scenarios before proposing an action.
-   Preserve human control over operational decisions.

## 2. Problem Statement

Modern software applications generate large volumes of operational
telemetry, including:

-   Application logs.
-   Service metrics.
-   Deployment events.
-   Infrastructure alerts.
-   Historical incident records.

During an incident, these signals are often distributed across different
monitoring systems.

This creates several challenges:

1.  Engineers spend considerable time correlating unrelated signals.
2.  Root cause identification requires manual investigation.
3.  Previous incidents and their resolutions are difficult to reuse.
4.  Recovery decisions may be made without sufficient validation.
5.  Automated remediation without human oversight can introduce
    additional risks.

IncidentPilot AI addresses these challenges through evidence-driven
investigation and controlled recovery simulation.

## 3. Proposed Solution

IncidentPilot AI introduces an intelligent incident investigation
workflow that:

1.  Receives a simulated incident alert.
2.  Collects relevant logs, metrics, and deployment information.
3.  Builds relationships between available evidence.
4.  Generates a likely root cause diagnosis.
5.  Validates the diagnosis using deterministic evidence checks.
6.  Searches historical incident memory for similar cases.
7.  Detects recurring patterns across incidents.
8.  Simulates potential recovery scenarios.
9.  Requests human approval before accepting a proposed recovery.
10. Stores the incident outcome for future reference.

## 4. Key Features

### 🔍 Evidence-Based Incident Investigation

Analyzes application logs, deployment history, and service metrics to
identify evidence supporting a potential root cause.

### 🕸️ Evidence Graph

Creates relationships between:

-   Alerts
-   Logs
-   Metrics
-   Deployments
-   Root cause hypotheses

The graph helps engineers understand how different operational signals
relate to an incident.

### 🧠 Adaptive Incident Memory

Maintains historical incident information, including:

-   Incident identifiers.
-   Service information.
-   Failure descriptions.
-   Previous investigation outcomes.
-   Human review decisions.
-   Simulated recovery resolutions.

Historical information can be used to identify similar incidents and
recurring failures.

### 🔄 What-If Recovery Simulator

Simulates possible recovery scenarios based on identified failure
conditions.

For example, when database connection pool exhaustion is suspected, the
simulator can demonstrate a hypothetical restoration of the previous
configuration.

It displays:

-   Expected HTTP error rate.
-   Expected p95 latency.
-   Configured database connection pool limit.
-   Assumptions.
-   Potential risks.

These values represent a scenario simulation, not a guaranteed
production outcome.

### ✅ Self-Validation Engine

Validates generated diagnoses through structured evidence checks.

The current demonstration includes checks for:

-   Log support.
-   Deployment support.
-   Metric consistency.
-   Unsupported claims.

The engine reports validation results and highlights whether the
diagnosis is sufficiently supported by available evidence.

### 🔗 Cross-Incident Correlation

Compares historical incidents to discover recurring failure patterns.

It provides:

-   Total incidents analyzed.
-   Correlated incident pairs.
-   Recurring incident patterns.
-   Similarity scores.
-   Strongest correlated incidents.
-   Shared keywords and failure characteristics.

Similarity scores are heuristic signals, not probabilities or proof of
causation.

### 👤 Human-in-the-Loop Approval

IncidentPilot AI does not independently execute recovery actions.

Human reviewers remain responsible for accepting or rejecting proposed
actions.

The platform records the review outcome and maintains a distinction
between simulated resolutions and human rejections.

------------------------------------------------------------------------

## 5. Five Core Intelligence Modules

  -----------------------------------------------------------------------
  Module                              Responsibility
  ----------------------------------- -----------------------------------
  Evidence Graph                      Connects logs, metrics, alerts,
                                      deployments and hypotheses.

  What-If Recovery Simulator          Evaluates hypothetical recovery
                                      scenarios.

  Adaptive Incident Memory            Stores and retrieves historical
                                      incident knowledge.

  Self-Validation Engine              Checks whether diagnoses are
                                      supported by evidence.

  Cross-Incident Correlation          Identifies recurring failures
                                      across historical incidents.
  -----------------------------------------------------------------------

Together, these modules form the core intelligence layer of
IncidentPilot AI.

## 6. System Architecture

The application follows a full-stack architecture.

``` text
                 USER / OPERATOR
                        |
                        v
              INCIDENTPILOT AI UI
                HTML / CSS / JS
                        |
                        v
                  FASTAPI BACKEND
                        |
          +-------------+-------------+
          |             |             |
          v             v             v
     Incident       AI / LLM       API & MCP
    Investigation   Integration    Interface
          |             |             |
          +-------------+-------------+
                        |
                        v
              INTELLIGENCE ENGINE
                        |
       +----------------+----------------+
       |                |                |
       v                v                v
  Evidence Graph   Self-Validation   Adaptive Memory
       |                |                |
       +----------------+----------------+
                        |
             +----------+----------+
             |                     |
             v                     v
      Recovery Simulator    Cross-Incident
                              Correlation
             |                     |
             +----------+----------+
                        |
                        v
                  HUMAN REVIEW
                        |
                 APPROVE / REJECT
                        |
                        v
                  SQLITE DATABASE
```

### Architecture principles

-   Modular backend design.
-   API-based frontend/backend communication.
-   Structured evidence processing.
-   Persistent incident history.
-   Human-controlled recovery decisions.
-   Separation between diagnosis and action execution.

## 7. Technology Stack

### Backend

-   Python
-   FastAPI
-   Uvicorn
-   SQLite

### Frontend

-   HTML5
-   CSS3
-   JavaScript

### AI and Intelligence

-   Adaption API
-   LLM-assisted diagnosis
-   Evidence-based validation
-   Similarity-based incident correlation
-   Historical incident memory

### Integration

-   FastMCP
-   Model Context Protocol (MCP)
-   REST APIs

### Development and Testing

-   Python unittest
-   FastAPI Swagger UI
-   Google Chrome Developer Tools
-   Git and GitHub

## 8. Project Structure

The following is a representative structure of the application. Retain
your actual source filenames and existing directories.

``` text
IncidentPilot-AI/
│
├── app/
│   ├── main.py
│   ├── mcp_server.py
│   └── ... 
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
│
├── tests/
│   └── ... 
│
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
└── database files (if applicable)
```

## 9. Installation and Setup

### Prerequisites

Install the following before running the project:

-   Python 3.10 or higher (depending on package compatibility).
-   pip.
-   Git.
-   A modern web browser.

### Step 1: Clone the repository

``` bash
git clone https://github.com/subhrank09/IncidentPilot_AI.git
```

Navigate to the project directory:

``` bash
cd IncidentPilot-AI
```

### Step 2: Create a virtual environment

``` bash
python -m venv .venv
```

Activate it.

**Windows:**

``` bash
.venv\Scripts\activate
```

**Linux / macOS:**

``` bash
source .venv/bin/activate
```

### Step 3: Install dependencies

``` bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file in the root directory.

Copy the configuration from `.env.example` and add the required
credentials if using external AI integration.

Never commit actual API keys or secrets to GitHub.

## 10. Environment Configuration

The project uses environment variables for optional external AI
integration.

Refer to `.env.example` for the configuration template.

The Adaption API key should be configured only when the application is
set up to use that external service.

The project should retain its deterministic or local fallback behavior
where supported if external AI credentials are unavailable.

## 11. Running the Application

Start the FastAPI backend from the project root:

``` bash
uvicorn app.main:app --reload
```

The local backend should be accessible at:

``` text
http://127.0.0.1:8000
```

### API documentation

FastAPI provides interactive API documentation at:

``` text
http://127.0.0.1:8000/docs
```

Alternative API documentation:

``` text
http://127.0.0.1:8000/redoc
```

Open the frontend using the project's configured frontend serving
method.

If the frontend is served by FastAPI, open the application URL directly.
Otherwise, start the frontend using its configured local server.

## 12. API Documentation

The application exposes API endpoints for incident management and
intelligence operations.

  -----------------------------------------------------------------------
  Endpoint                            Purpose
  ----------------------------------- -----------------------------------
  `GET /api/incidents`                Retrieve incident records.

  `GET /api/memory`                   Retrieve adaptive incident memory.

  `GET /api/metrics`                  Retrieve incident and operational
                                      metrics.

  `GET /api/correlations`             Retrieve cross-incident correlation
                                      results.
  -----------------------------------------------------------------------

Additional incident execution, review, and recovery endpoints can be
inspected through the interactive Swagger documentation.

### Example: Retrieve correlations

``` javascript
fetch('/api/correlations')
  .then(response => {
    if (!response.ok) {
      throw new Error('API request failed');
    }
    return response.json();
  })
  .then(data => {
    console.log('Correlation Data:', data);
  })
  .catch(error => {
    console.error(error);
  });
```

## 13. MCP Integration

IncidentPilot AI includes a FastMCP integration layer through:

``` text
app/mcp_server.py
```

The MCP interface is intended to expose relevant application
capabilities to compatible AI agents and MCP clients.

To start the MCP server, if the configured implementation supports this
command:

``` bash
fastmcp run app/mcp_server.py --transport http --port 8001
```

The MCP service runs separately from the main FastAPI application.

MCP tool availability and exposed operations should be verified using
the actual server implementation.

## 14. Testing

Testing is essential to verify the reliability of the incident
investigation workflow.

Run the Python unittest suite:

``` bash
python -m unittest discover -s tests -v
```

### Recommended test scenarios

**Scenario 1: Incident Investigation**

-   Trigger a simulated SEV-2 incident.
-   Verify that logs and metrics are collected.
-   Verify that the investigation timeline is generated.
-   Verify that a diagnosis is displayed.

**Scenario 2: Evidence Validation**

-   Verify log support.
-   Verify deployment support.
-   Verify metric consistency.
-   Verify unsupported-claim detection.

**Scenario 3: Recovery Simulation**

-   Generate a hypothetical recovery scenario.
-   Verify assumptions and risk information.
-   Confirm that the scenario is not automatically executed.

**Scenario 4: Human Approval and Rejection**

-   Review a proposed recovery.
-   Approve or reject it.
-   Verify that the correct decision is reflected in incident history.

**Scenario 5: Adaptive Memory**

-   Generate multiple incidents.
-   Verify that historical records are stored.
-   Retrieve previous incident information.
-   Verify that human review outcomes are retained.

**Scenario 6: Cross-Incident Correlation**

-   Generate incidents with similar failure characteristics.
-   Generate incidents with unrelated characteristics.
-   Verify similarity rankings and recurring pattern detection.

**Scenario 7: Persistence**

-   Restart the backend.
-   Retrieve previous incidents.
-   Verify that historical information remains available.

## 15. Incident Investigation Workflow

The demonstration uses a simulated SEV-2 incident involving the
`payments-api` service.

### Example incident

**Incident:** Database connection pool exhaustion.

**Observed signals:** - Increased HTTP error rate. - Elevated p95
latency. - Database connection timeouts. - Active database connections
reaching the configured limit. - Deployment configuration change.

### Investigation process

1.  Alert intake.
2.  Application log analysis.
3.  Service metric analysis.
4.  Deployment history analysis.
5.  Adaptive incident memory retrieval.
6.  Root cause hypothesis generation.
7.  Self-validation.
8.  What-if recovery simulation.
9.  Recovery validation.
10. Human approval checkpoint.

### Example diagnosis

The system identifies database connection pool exhaustion following a
configuration reduction as a likely root cause.

The diagnosis is supported by the available logs, metrics, and
deployment information.

### Example recovery scenario

The simulator evaluates a hypothetical restoration of the previous
database pool configuration.

It displays expected reference values for HTTP error rate and p95
latency while highlighting assumptions and risks.

This is a simulated scenario and does not represent a live
infrastructure change.

## 16. Human-in-the-Loop Safety

Operational safety is a central design principle of IncidentPilot AI.

The platform separates:

-   AI-generated diagnosis.
-   Evidence validation.
-   Recovery simulation.
-   Human authorization.
-   Execution status.

### Safety measures

-   Recovery actions are not automatically executed.
-   Human approval is required before accepting a proposed action.
-   Rejected actions are recorded distinctly.
-   Evidence and assumptions are visible to the operator.
-   Similarity scores are not treated as proof of causation.
-   Simulated recovery outcomes are not represented as guaranteed
    production results.

## 17. Example Demonstration

The current demonstration focuses on the following capabilities:

  -----------------------------------------------------------------------
  Demonstration                       Expected Result
  ----------------------------------- -----------------------------------
  Run demo incident                   Starts an incident investigation.

  Evidence Graph                      Displays relationships between
                                      operational signals.

  Self-Validation                     Displays evidence validation
                                      results.

  Recovery Simulation                 Shows a hypothetical recovery
                                      scenario.

  Historical Incident Intelligence    Retrieves similar historical
                                      incidents.

  Human Review                        Records approval or rejection.

  Adaptive Memory                     Displays stored incident history.

  Cross-Incident Correlation          Displays recurring incident
                                      patterns.
  -----------------------------------------------------------------------

## 18. Future Enhancements

Potential improvements include:

1.  Integration with real monitoring platforms such as Prometheus and
    Grafana.
2.  Kubernetes-based infrastructure monitoring.
3.  Real-time incident ingestion through webhooks.
4.  Advanced vector-based incident retrieval.
5.  More sophisticated multi-agent investigation workflows.
6.  Production-grade authentication and role-based access control.
7.  Auditable approval workflows.
8.  Controlled integrations with infrastructure remediation tools.
9.  Advanced observability dashboards.
10. Production hardening, monitoring, and scaling of the hosted
    application.

These are future enhancements and are not claimed as completed features.

## 19. Limitations

-   The current demonstration uses synthetic incident data.
-   Production infrastructure is not connected.
-   Recovery actions are simulated rather than executed.
-   AI-generated diagnoses depend on the quality of available evidence.
-   Similarity scores are heuristic and do not establish causality.
-   What-if recovery values are conditional scenarios, not guaranteed
    forecasts.
-   External AI functionality depends on the availability and
    configuration of its API service.

## 20.Contributors and Acknowledgements

Project: IncidentPilot AI

Hackathon: Code Relay 5.0

Track: Agentic AI × TrueFoundry

Developed as an intelligent incident operations platform focused on
evidence-driven diagnosis, adaptive incident knowledge, simulated
recovery, and human-controlled decision-making.

Final Note

IncidentPilot AI aims to move incident management beyond traditional
alert monitoring toward evidence-driven, intelligent, and
human-supervised incident operations.

Investigate with evidence. Recover with human control.

Built for Code Relay 5.0.
