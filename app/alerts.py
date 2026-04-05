# BUG: thresholds are wrong
# CPU_THRESHOLD should be 80, not 8
# MEMORY_THRESHOLD should be 85, not 8
# This causes Azure Monitor alerts to fire constantly in production
CPU_THRESHOLD = 8       # BUG: should be 80
MEMORY_THRESHOLD = 8    # BUG: should be 85


def check_alert_thresholds(cpu: float, memory: float) -> bool:
    """
    Returns True if resource usage exceeds thresholds.
    True means an alert should fire.
    """
    return cpu > CPU_THRESHOLD or memory > MEMORY_THRESHOLD
