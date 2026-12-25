"""Zero-dependency Robotics Kinematics, SE(2) Transforms & Control (Python 3.9+ stdlib).

Provides:
- 2-DOF planar forward & analytical inverse kinematics (elbow-up / elbow-down)
- SE(2) rigid-body 2D pose composition
- Minimum-jerk (5th-order polynomial) smooth trajectory planner
- Discrete PID controller with integral anti-windup clamping
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class Pose2D:
    x: float
    y: float
    theta: float  # radians

    def compose(self, delta: "Pose2D") -> "Pose2D":
        """Compose two SE(2) rigid-body transformations."""
        c = math.cos(self.theta)
        s = math.sin(self.theta)
        return Pose2D(
            x=self.x + c * delta.x - s * delta.y,
            y=self.y + s * delta.x + c * delta.y,
            theta=self.theta + delta.theta,
        )


def forward_kinematics_2dof(l1: float, l2: float, theta1: float, theta2: float) -> Tuple[float, float]:
    """Compute end-effector (x, y) for a 2-DOF planar manipulator."""
    if l1 <= 0 or l2 <= 0:
        raise ValueError("Link lengths l1 and l2 must be positive")
    x = l1 * math.cos(theta1) + l2 * math.cos(theta1 + theta2)
    y = l1 * math.sin(theta1) + l2 * math.sin(theta1 + theta2)
    return (x, y)


def inverse_kinematics_2dof(
    l1: float,
    l2: float,
    x: float,
    y: float,
    elbow_up: bool = False,
) -> Tuple[float, float]:
    """Analytical inverse kinematics for a 2-DOF planar arm."""
    if l1 <= 0 or l2 <= 0:
        raise ValueError("Link lengths l1 and l2 must be positive")
    dist_sq = x * x + y * y
    cos_t2 = (dist_sq - l1 * l1 - l2 * l2) / (2.0 * l1 * l2)
    if cos_t2 < -1.0 - 1e-9 or cos_t2 > 1.0 + 1e-9:
        raise ValueError(f"Target ({x}, {y}) is outside workspace reach [{abs(l1 - l2)}, {l1 + l2}]")
    cos_t2 = max(-1.0, min(1.0, cos_t2))
    sin_mag = math.sqrt(max(0.0, 1.0 - cos_t2 * cos_t2))
    sin_t2 = -sin_mag if elbow_up else sin_mag
    theta2 = math.atan2(sin_t2, cos_t2)
    k1 = l1 + l2 * cos_t2
    k2 = l2 * sin_t2
    theta1 = math.atan2(y, x) - math.atan2(k2, k1)
    return (theta1, theta2)


def minimum_jerk_trajectory(
    start: float,
    goal: float,
    duration_s: float,
    steps: int = 20,
) -> List[Dict[str, float]]:
    """Generate a smooth 5th-order minimum-jerk trajectory with zero boundary velocity/accel."""
    if duration_s <= 0 or steps < 2:
        raise ValueError("duration_s must be > 0 and steps >= 2")
    points: List[Dict[str, float]] = []
    delta = goal - start
    for i in range(steps):
        tau = i / float(steps - 1)
        t = tau * duration_s
        s = 10.0 * (tau**3) - 15.0 * (tau**4) + 6.0 * (tau**5)
        ds_dt = (30.0 * (tau**2) - 60.0 * (tau**3) + 30.0 * (tau**4)) / duration_s
        points.append(
            {
                "t": round(t, 4),
                "position": round(start + delta * s, 6),
                "velocity": round(delta * ds_dt, 6),
            }
        )
    return points


@dataclass
class PIDController:
    kp: float
    ki: float
    kd: float
    integral_limit: float = 10.0
    output_limit: float = 100.0
    _integral: float = 0.0
    _prev_error: float = 0.0

    def step(self, setpoint: float, measurement: float, dt: float) -> float:
        if dt <= 0:
            raise ValueError("dt must be positive")
        error = setpoint - measurement
        self._integral = max(
            -self.integral_limit,
            min(self.integral_limit, self._integral + error * dt),
        )
        derivative = (error - self._prev_error) / dt
        self._prev_error = error
        raw = self.kp * error + self.ki * self._integral + self.kd * derivative
        return max(-self.output_limit, min(self.output_limit, raw))
