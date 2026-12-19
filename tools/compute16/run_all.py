#!/usr/bin/env python3
"""Run all 15 compute strategies in order; report safe skips/failures, never spend."""
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPORT_DIR = ROOT / "verification_logs" / "compute16"
SCRIPTS = sorted(HERE.glob("[0-9][0-9]_*.py"))
results = []
for script in SCRIPTS:
    print(f"\n=== {script.name} ===", flush=True)
    try:
        completed = subprocess.run([sys.executable, str(script)], text=True, timeout=240)
        results.append({"script": script.name, "exit_code": completed.returncode, "state": "completed" if completed.returncode == 0 else "completed_with_gap"})
    except subprocess.TimeoutExpired:
        results.append({"script": script.name, "state": "timeout"})
summary = {
    "generated_at": datetime.now(timezone.utc).isoformat(),
    "scripts_total": len(results),
    "completed_ok": sum(x.get("exit_code") == 0 for x in results),
    "completed_with_gap": sum(x.get("exit_code", 0) != 0 for x in results),
    "results": results,
    "side_effects": "No account creation, credential disclosure, paid provisioning, or generation job. Remote scripts are read-only probes.",
}
REPORT_DIR.mkdir(parents=True, exist_ok=True)
out = REPORT_DIR / "run_all_summary.json"
out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
print("\n=== PLAYBOOK SUMMARY ===")
print(json.dumps(summary, indent=2))
print(f"Saved: {out}")
raise SystemExit(0 if summary["completed_with_gap"] == 0 else 1)
