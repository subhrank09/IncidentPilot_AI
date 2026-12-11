"""Safe local validation. No shell commands or production infrastructure are touched."""

def validate_recovery_plan(plan):
    allowed = {"rollback_to_previous_release", "increase_db_pool_in_simulation"}
    action = plan.get("action")
    if action not in allowed:
        return {"valid":False,"reason":"Action is not on the demo allow-list."}
    if action == "rollback_to_previous_release" and plan.get("target_release") != "payments-api:v2.8.0":
        return {"valid":False,"reason":"Target release is not the known previous synthetic release."}
    return {"valid":True,"reason":"Plan passed local policy and target validation.","sandbox":"simulated-isolated-validator"}

def execute_simulated_action(plan):
    """Demo-only action. This changes demo state, never a real service."""
    validation = validate_recovery_plan(plan)
    if not validation["valid"]:
        raise ValueError(validation["reason"])
    return {
        "executed":True,
        "mode":"SIMULATION_ONLY",
        "action":plan["action"],
        "target":plan.get("target_release","synthetic-config"),
        "result":"Simulated recovery completed; no external system was modified."
    }
