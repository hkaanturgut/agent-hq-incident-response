from app.alerts import check_alert_thresholds


def test_no_alert_when_within_thresholds():
    assert check_alert_thresholds(cpu=10.0, memory=50.0) is False


def test_alert_when_cpu_exceeds_threshold():
    # BUG: this test passes at threshold=8 but will fail once bug is fixed to 80
    assert check_alert_thresholds(cpu=9.0, memory=50.0) is True


def test_alert_when_memory_exceeds_threshold():
    assert check_alert_thresholds(cpu=5.0, memory=9.0) is True
