"""Command-line interface for physai (robotics kinematics & VLA safety auditor)."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from physai import __version__
from physai.kinematics import (
    forward_kinematics_2dof,
    inverse_kinematics_2dof,
    minimum_jerk_trajectory,
)
from physai.safety import audit_safety_envelope, sample_vla_fleet


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="physai-cli",
        description="Physical AI Robotics Kinematics, Trajectory & VLA Safety Envelope Toolkit",
    )
    parser.add_argument("--version", action="version", version=f"physai-cli {__version__}")

    sub = parser.add_subparsers(dest="command")

    ik_p = sub.add_parser("ik", help="Solve 2-DOF planar inverse kinematics and verify FK")
    ik_p.add_argument("--l1", type=float, default=0.6)
    ik_p.add_argument("--l2", type=float, default=0.4)
    ik_p.add_argument("--x", type=float, default=0.55)
    ik_p.add_argument("--y", type=float, default=0.45)

    traj_p = sub.add_parser("trajectory", help="Generate a 5th-order minimum-jerk trajectory")
    traj_p.add_argument("--start", type=float, default=0.0)
    traj_p.add_argument("--goal", type=float, default=1.0)
    traj_p.add_argument("--duration", type=float, default=2.0)
    traj_p.add_argument("--steps", type=int, default=11)

    sub.add_parser("safety-audit", help="Run ISO/TS 15066 & VLA safety envelope fleet audit")

    args = parser.parse_args(argv)
    if args.command == "ik":
        t1, t2 = inverse_kinematics_2dof(args.l1, args.l2, args.x, args.y)
        fx, fy = forward_kinematics_2dof(args.l1, args.l2, t1, t2)
        result = {
            "target": [args.x, args.y],
            "theta1_rad": round(t1, 6),
            "theta2_rad": round(t2, 6),
            "verified_fk": [round(fx, 6), round(fy, 6)],
        }
    elif args.command == "trajectory":
        result = {
            "start": args.start,
            "goal": args.goal,
            "duration_s": args.duration,
            "points": minimum_jerk_trajectory(args.start, args.goal, args.duration, args.steps),
        }
    elif args.command == "safety-audit":
        result = audit_safety_envelope(sample_vla_fleet())
    else:
        parser.print_help()
        return 0

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
