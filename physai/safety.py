"""ISO 10218 / ISO/TS 15066 Collaborative Robot & VLA Safety Envelope Auditor.

Zero-dependency (Python 3.9+ stdlib):
- Evaluates Vision-Language-Action (VLA) control loop latency against real-time deadline
- Verifies collaborative TCP speed, joint torque, and stopping-distance separation margins
- Emits deterministic SHA-256 safety certification digest
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Sequence


@dataclass(frozen=True)
class RobotSafetyTelemetry:
    robot_id: str
    tcp_speed_m_s: float
    max_joint_torque_nm: float
    vla_inference_latency_ms: float
    human_separation_m: float
    max_decel_m_s2: float = 4.0
    estop_healthy: bool = True


@dataclass(frozen=True)
class SafetyLimits:
    max_collab_tcp_speed_m_s: float = 0.25  # ISO/TS 15066 low-speed collaborative envelope
    max_joint_torque_nm: float = 35.0
    max_vla_latency_ms: float = 50.0  # 20 Hz minimum VLA policy loop
    min_separation_buffer_m: float = 0.15


def audit_safety_envelope(
    fleet: Sequence[RobotSafetyTelemetry],
    limits: SafetyLimits = SafetyLimits(),
) -> Dict[str, Any]:
    """Audit collaborative robots against speed, torque, stopping-distance, and VLA latency limits."""
    results: List[Dict[str, Any]] = []
    halt_robots: List[str] = []
    penalty = 0.0

    for bot in fleet:
        violations: List[Dict[str, str]] = []
        reaction_s = bot.vla_inference_latency_ms / 1000.0
        stopping_dist_m = (
            bot.tcp_speed_m_s * reaction_s
            + (bot.tcp_speed_m_s**2) / (2.0 * max(bot.max_decel_m_s2, 0.1))
        )
        required_sep_m = stopping_dist_m + limits.min_separation_buffer_m

        if not bot.estop_healthy:
            violations.append({"severity": "critical", "code": "ESTOP_FAULT", "detail": "Hardware E-Stop circuit unhealthy"})
            penalty += 40.0
        if bot.human_separation_m < required_sep_m:
            violations.append(
                {
                    "severity": "critical",
                    "code": "SEPARATION_BREACH",
                    "detail": f"Separation {bot.human_separation_m:.3f}m < required {required_sep_m:.3f}m",
                }
            )
            penalty += 30.0
        if bot.tcp_speed_m_s > limits.max_collab_tcp_speed_m_s:
            violations.append(
                {
                    "severity": "high",
                    "code": "TCP_OVERSPEED",
                    "detail": f"TCP speed {bot.tcp_speed_m_s} m/s exceeds {limits.max_collab_tcp_speed_m_s} m/s",
                }
            )
            penalty += 15.0
        if bot.max_joint_torque_nm > limits.max_joint_torque_nm:
            violations.append(
                {
                    "severity": "high",
                    "code": "TORQUE_LIMIT",
                    "detail": f"Joint torque {bot.max_joint_torque_nm} Nm exceeds {limits.max_joint_torque_nm} Nm",
                }
            )
            penalty += 15.0
        if bot.vla_inference_latency_ms > limits.max_vla_latency_ms:
            violations.append(
                {
                    "severity": "medium",
                    "code": "VLA_LATENCY",
                    "detail": f"VLA latency {bot.vla_inference_latency_ms} ms exceeds {limits.max_vla_latency_ms} ms",
                }
            )
            penalty += 10.0

        verdict = "HALT" if any(v["severity"] == "critical" for v in violations) else ("WARN" if violations else "PASS")
        if verdict == "HALT":
            halt_robots.append(bot.robot_id)

        results.append(
            {
                **asdict(bot),
                "stopping_distance_m": round(stopping_dist_m, 4),
                "required_separation_m": round(required_sep_m, 4),
                "verdict": verdict,
                "violations": violations,
            }
        )

    safety_score = max(0.0, round(100.0 - penalty, 2))
    core = {
        "total_robots": len(fleet),
        "passing_robots": sum(1 for r in results if r["verdict"] == "PASS"),
        "halt_robots": halt_robots,
        "safety_score": safety_score,
        "fleet_status": "SAFE_TO_OPERATE" if not halt_robots and safety_score >= 85.0 else "SAFETY_INTERLOCK_TRIGGERED",
        "results": results,
    }
    canonical = json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {**core, "attestation_sha256": hashlib.sha256(canonical).hexdigest()}


def sample_vla_fleet() -> List[RobotSafetyTelemetry]:
    return [
        RobotSafetyTelemetry("cobot-cell-01", tcp_speed_m_s=0.18, max_joint_torque_nm=18.0, vla_inference_latency_ms=22.0, human_separation_m=0.85),
        RobotSafetyTelemetry("humanoid-lab-02", tcp_speed_m_s=0.45, max_joint_torque_nm=42.0, vla_inference_latency_ms=85.0, human_separation_m=0.12),
    ]
