# Physical AI (`pai`)

Curated Physical AI / Embodied Intelligence research hub (`PHYSICAL_AI_RESOURCES.md`, auto-updated weekly from arXiv) paired with the zero-dependency **`physai-toolkit`** Python library and **`physai-cli`** (`v1.0.0`).

## Capabilities
- **Kinematics & Control (`physai/kinematics.py`)**: 2-DOF planar Forward & Analytical Inverse Kinematics, SE(2) pose composition, 5th-order minimum-jerk trajectory planner, and discrete PID controller with anti-windup.
- **Collaborative Safety & VLA Auditor (`physai/safety.py`)**: ISO 10218 / ISO/TS 15066 speed, joint torque, E-Stop, stopping-distance separation margin, and Vision-Language-Action (VLA) latency deadline auditing with canonical SHA-256 attestation digests.
- **CLI (`physai-cli`)**:
  ```bash
  physai-cli --version
  physai-cli ik --l1 0.6 --l2 0.4 --x 0.55 --y 0.45
  physai-cli trajectory --start 0.0 --goal 1.0 --duration 2.0
  physai-cli safety-audit
  ```

## Resources
See [PHYSICAL_AI_RESOURCES.md](PHYSICAL_AI_RESOURCES.md) for curated robotics foundation models, simulators, and weekly arXiv digests.
