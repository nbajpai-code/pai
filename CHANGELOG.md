# Changelog

All notable changes to this project are documented in this file.

## [1.0.0] - 2026-12-25

### Added
- **Kinematics & Control Engine** (`physai/kinematics.py`): 2-DOF planar FK/IK, SE(2) pose composition, 5th-order minimum-jerk trajectory planner, and discrete PID controller with anti-windup.
- **ISO/TS 15066 & VLA Safety Envelope Auditor** (`physai/safety.py`): TCP speed, joint torque, stopping-distance separation margin, E-Stop health, and VLA inference latency auditing with canonical SHA-256 attestation.
- **Packaged CLI** (`physai-cli` via `pyproject.toml` and `physai/cli.py`): `--version`, `ik`, `trajectory`, and `safety-audit` subcommands.
- **CI & Automated Release Pipeline** (`.github/workflows/ci.yml`, `.github/workflows/release.yml`): Ruff, Bandit, pytest, sdist/wheel build, clean install smoke test, `SHA256SUMS.txt`, and GitHub Release publishing.
- **Documentation & Governance** (`README.md`, `LICENSE`, `SECURITY.md`).
