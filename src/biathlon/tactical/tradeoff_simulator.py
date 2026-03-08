from __future__ import annotations

import argparse

from biathlon.features.tactical_features import expected_total_time


def main() -> None:
    parser = argparse.ArgumentParser(description="Biathlon tactical trade-off simulator")
    parser.add_argument("--ski-time", type=float, required=True, help="Total ski time in seconds")
    parser.add_argument("--shoot-time", type=float, required=True, help="Total shooting time in seconds")
    parser.add_argument("--miss-prob", type=float, required=True, help="Miss probability between 0 and 1")
    parser.add_argument(
        "--penalty-seconds",
        type=float,
        default=24.0,
        help="Penalty seconds per miss (default: 24)",
    )
    args = parser.parse_args()

    total = expected_total_time(
        ski_time=args.ski_time,
        shoot_time=args.shoot_time,
        miss_probability=args.miss_prob,
        miss_penalty_seconds=args.penalty_seconds,
    )

    print(f"Expected total time: {total:.2f} seconds")


if __name__ == "__main__":
    main()
