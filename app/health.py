import psutil


def get_health_status() -> dict:
    """Returns current CPU and memory usage percentages."""
    return {
        "cpu": psutil.cpu_percent(interval=1),
        "memory": psutil.virtual_memory().percent,
    }
