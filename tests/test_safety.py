"""Tests for ISO/TS 15066 collaborative robot and VLA safety envelope auditor."""

from __future__ import annotations

from physai.safety import (
    RobotSafetyTelemetry,
    audit_safety_envelope,
    sample_vla_fleet,
)


def test_vla_fleet_audit_flags_separation_and_latency() -> None:
    report = audit_safety_envelope(sample_vla_fleet())
    assert report["total_robots"] == 2
    assert report["passing_robots"] == 1
    assert report["halt_robots"] == ["humanoid-lab-02"]
    assert report["fleet_status"] == "SAFETY_INTERLOCK_TRIGGERED"
    assert len(report["attestation_sha256"]) == 64

    report2 = audit_safety_envelope(sample_vla_fleet())
    assert report["attestation_sha256"] == report2["attestation_sha256"]


def test_compliant_cobot_scores_100() -> None:
    clean = audit_safety_envelope(
        [RobotSafetyTelemetry("cobot-safe", tcp_speed_m_s=0.20, max_joint_torque_nm=15.0, vla_inference_latency_ms=20.0, human_separation_m=0.75)]
    )
    assert clean["safety_score"] == 100.0
    assert clean["fleet_status"] == "SAFE_TO_OPERATE"
