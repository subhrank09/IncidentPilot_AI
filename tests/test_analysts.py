from app.agents.analysts import analyse_logs, analyse_metrics, identify_root_cause
from app import data_sources

def test_demo_detects_pool_regression():
    logs=analyse_logs(data_sources.get_logs())
    metrics=analyse_metrics(data_sources.get_metrics())
    root=identify_root_cause(logs,metrics,data_sources.get_deployments())
    assert "connection pool" in root["title"].lower()
    assert root["confidence"] >= 0.9
