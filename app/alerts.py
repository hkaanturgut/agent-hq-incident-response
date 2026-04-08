CPU_THRESHOLD = 80
MEMORY_THRESHOLD = 85


def check_alert_thresholds(cpu: float, memory: float) -> bool:
    """
    Returns True if resource usage exceeds thresholds.
    True means an alert should fire.
    """
    return cpu > CPU_THRESHOLD or memory > MEMORY_THRESHOLD
