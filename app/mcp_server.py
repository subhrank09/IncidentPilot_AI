"""FastMCP adapter for exposing IncidentPilot synthetic tools to TrueForge.

Run from repository root: fastmcp run app/mcp_server.py --transport http --port 8001
Keep this demo bound to localhost during development.
"""
from fastmcp import FastMCP
from app import data_sources
from app.safety import validate_recovery_plan, execute_simulated_action

mcp = FastMCP("IncidentPilot Synthetic Incident Tools")

@mcp.tool
def get_alert() -> dict:
    """Fetch the current synthetic incident alert."""
    return data_sources.get_alert()

@mcp.tool
def get_logs() -> list[dict]:
    """Fetch synthetic application log evidence for the current incident."""
    return data_sources.get_logs()

@mcp.tool
def get_metrics() -> dict:
    """Fetch synthetic service metrics and baselines."""
    return data_sources.get_metrics()

@mcp.tool
def get_deployments() -> list[dict]:
    """Fetch recent synthetic deployment/configuration history."""
    return data_sources.get_deployments()

@mcp.tool
def validate_recovery(action: str, target_release: str) -> dict:
    """Validate a proposed recovery against the local synthetic-demo allow-list."""
    return validate_recovery_plan({"action": action, "target_release": target_release})

@mcp.tool
def execute_simulated_rollback(action: str, target_release: str) -> dict:
    """SIMULATION ONLY: execute an allow-listed local demo action. Configure TrueForge Tool Approval for this tool before enabling it."""
    return execute_simulated_action({"action": action, "target_release": target_release})
