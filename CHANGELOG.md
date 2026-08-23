# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Added

- Added architecture documentation in `docs/ARCHITECTURE.md`.
- Added contribution guidelines in `CONTRIBUTING.md`.
- Improved `README.md` with architecture, dependency graph, and documentation links.
- Added repository research and agent workflow guidance to `CONTRIBUTING.md`.
- Added `scripts/automation/agent_scale_ramp.py` for deterministic staged multi-agent scale simulations with threshold enforcement and JSON reporting.
- Added `scripts/automation/backup_restore_drill.sh` for backup/restore resilience drills with integrity checks.
- Added `.github/workflows/rabbitsync-automation-platform.yml` integrating build/test, dependency security review, load-ramp simulation, backup/restore validation, and release gating.
- Added `docs/operations/RABBITSYNC_AUTOMATION_PLATFORM.md` describing automation scope, outputs, and acceptance criteria.
