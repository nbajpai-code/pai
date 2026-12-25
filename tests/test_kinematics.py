"""Tests for Physical AI kinematics, SE(2) poses, trajectories, and PID control."""

from __future__ import annotations

import math

import pytest

from physai.kinematics import (
    PIDController,
    Pose2D,
    forward_kinematics_2dof,
    inverse_kinematics_2dof,
    minimum_jerk_trajectory,
)


def test_fk_ik_roundtrip_and_unreachable_guard() -> None:
    l1, l2 = 0.6, 0.4
    target = (0.55, 0.45)
    t1, t2 = inverse_kinematics_2dof(l1, l2, *target, elbow_up=False)
    x, y = forward_kinematics_2dof(l1, l2, t1, t2)
    assert math.isclose(x, target[0], abs_tol=1e-6)
    assert math.isclose(y, target[1], abs_tol=1e-6)

    with pytest.raises(ValueError):
        inverse_kinematics_2dof(l1, l2, 2.5, 0.0)


def test_se2_pose_composition() -> None:
    p1 = Pose2D(1.0, 0.0, math.pi / 2.0)
    p2 = Pose2D(1.0, 0.0, 0.0)
    out = p1.compose(p2)
    assert math.isclose(out.x, 1.0, abs_tol=1e-6)
    assert math.isclose(out.y, 1.0, abs_tol=1e-6)


def test_minimum_jerk_and_pid_convergence() -> None:
    traj = minimum_jerk_trajectory(0.0, 1.0, duration_s=2.0, steps=11)
    assert traj[0]["position"] == 0.0 and traj[0]["velocity"] == 0.0
    assert traj[-1]["position"] == 1.0 and traj[-1]["velocity"] == 0.0

    pid = PIDController(kp=4.0, ki=0.5, kd=0.2)
    pos = 0.0
    for _ in range(40):
        u = pid.step(setpoint=1.0, measurement=pos, dt=0.05)
        pos += u * 0.05
    assert abs(1.0 - pos) < 0.05
