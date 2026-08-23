# Rabbitsync Automation Platform

This repository now includes an integrated automation workflow for CI, security checks, scale-ramp simulation, backup/restore drills, and release gating.

## Scope

- Repository scope: this repository checkout
- Workflow file: `.github/workflows/rabbitsync-automation-platform.yml`
- Automation scripts:
  - `scripts/automation/agent_scale_ramp.py`
  - `scripts/automation/backup_restore_drill.sh`

## What It Runs

1. **Swift Build & Test**
   - `swift build -v`
   - `swift test -v`
2. **Dependency Security Review** (PR only)
   - `actions/dependency-review-action@v4`
3. **Load Ramp Simulation**
   - Deterministic staged ramp beginning at 100 agents
   - 10x growth until 1,000,000 agents
   - Linear growth post-1M (`--post-million-step`, default `1,000,000`)
   - Threshold checks:
     - `--max-latency-ms` (default `3000`)
     - `--min-success-rate` (default `0.994`)
4. **Backup/Restore Drill**
   - Creates a compressed repository backup (excluding `.git` and `artifacts`)
   - Restores backup to a drill directory
   - Verifies restored `Sources/` file count matches original
5. **Release Gate**
   - Blocks release if build/test, load ramp, or backup/restore fails
   - Creates GitHub release notes for `v*` tags after successful gate

## Expected Outputs

- Load simulation report:
  - `artifacts/agent-scale-ramp-report.json`
- Backup drill artifacts:
  - `artifacts/backup-drill/repo-backup.tgz`
  - `artifacts/backup-drill/restore/...`
- GitHub Actions artifacts:
  - `agent-scale-ramp-report`
  - `backup-drill-artifacts`

## Workflow Inputs (manual dispatch)

- `max_agents` (workflow default: `10000000`)
- `max_latency_ms` (default: `3000`)
- `min_success_rate` (default: `0.994`)

## Acceptance Criteria

The workflow is considered **done/passing** when all of the following are true:

1. Swift build and tests pass.
2. Dependency review passes for pull requests.
3. Every load-ramp stage satisfies latency and success-rate thresholds.
4. Backup/restore drill restores the repository snapshot successfully and verifies integrity check.
5. Release gate passes and (for `v*` tags) release notes are published.

## Local Verification

```bash
python3 scripts/automation/agent_scale_ramp.py --max-agents 1000000 --output artifacts/agent-scale-ramp-report.json
scripts/automation/backup_restore_drill.sh
```
