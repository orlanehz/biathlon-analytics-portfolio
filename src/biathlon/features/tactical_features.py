from __future__ import annotations


def expected_total_time(
    ski_time: float,
    shoot_time: float,
    miss_probability: float,
    miss_penalty_seconds: float,
    shots: int = 20,
) -> float:
    expected_penalty = shots * miss_probability * miss_penalty_seconds
    return ski_time + shoot_time + expected_penalty
