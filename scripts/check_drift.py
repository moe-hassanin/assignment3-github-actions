import json
import os
import sys
from pathlib import Path

# Exit codes:
#   0  -> NO DRIFT
#   10 -> DRIFT DETECTED (expected workflow decision, not a failure)
#   2  -> the check itself failed (missing/invalid input)

try:
    metrics_file = Path(
        os.environ.get("METRICS_FILE", "artifacts/monitor_metrics.json")
    )
    baseline_accuracy = float(os.environ.get("BASELINE_ACCURACY", "0.892"))
    allowed_drop = float(os.environ.get("ALLOWED_ACCURACY_DROP", "0.10"))
except ValueError as exc:
    print(f"ERROR: Invalid configuration value: {exc}")
    sys.exit(2)

if not metrics_file.exists():
    print(f"ERROR: Metrics file not found: {metrics_file}")
    sys.exit(2)

try:
    metrics = json.loads(metrics_file.read_text())
    current_accuracy = float(metrics["accuracy"])
except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
    print(f"ERROR: Could not read accuracy from {metrics_file}: {exc}")
    sys.exit(2)

threshold = baseline_accuracy - allowed_drop

print(f"Baseline accuracy: {baseline_accuracy:.4f}")
print(f"Current accuracy:  {current_accuracy:.4f}")
print(f"Allowed drop:     {allowed_drop:.4f}")
print(f"Drift threshold:   {threshold:.4f}")

if current_accuracy < threshold:
    print("DRIFT DETECTED")
    print("Retraining is required.")
    sys.exit(10)

print("NO DRIFT")
print("Model remains within the accepted performance range.")
sys.exit(0)
