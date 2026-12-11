from app.safety import validate_recovery_plan, execute_simulated_action

def test_known_synthetic_rollback_is_valid():
    p={"action":"rollback_to_previous_release","target_release":"payments-api:v2.8.0"}
    assert validate_recovery_plan(p)["valid"] is True

def test_unknown_target_is_blocked():
    p={"action":"rollback_to_previous_release","target_release":"production"}
    assert validate_recovery_plan(p)["valid"] is False

def test_unlisted_action_is_blocked():
    assert validate_recovery_plan({"action":"delete_database"})["valid"] is False
