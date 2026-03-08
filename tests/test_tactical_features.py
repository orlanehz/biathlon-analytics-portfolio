from biathlon.features.tactical_features import expected_total_time


def test_expected_total_time():
    value = expected_total_time(
        ski_time=1400,
        shoot_time=130,
        miss_probability=0.1,
        miss_penalty_seconds=24,
        shots=20,
    )
    assert value == 1578
