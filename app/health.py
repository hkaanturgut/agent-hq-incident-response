import psutil


def get_health_status() -> dict:
    """Returns current CPU and memory usage percentages."""
    # BUG: hardcoded values simulating a CPU spike — should use real metrics
    return {"cpu": 95.0, "memory": 80.0}
