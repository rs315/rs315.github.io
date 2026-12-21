import json
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))

from module2 import LLMPrice
from run_limits import judge_spend

cfg = json.loads((ROOT / "config.json").read_text())

files = list(
    (ROOT.parent / "runs").glob(
        f"*/*/{cfg['run_id']}/recovery-state.json"
    )
)

assert len(files) == 1

state = json.loads(files[0].read_text())
review_file = ROOT / "initial_reviews.json"
reviews = json.loads(review_file.read_text())

assert state["recovery_verified"]
assert len(reviews) == 10

def dt(value):
    return datetime.fromisoformat(value)

start = dt(state["started"])
end = datetime.fromtimestamp(
    review_file.stat().st_mtime,
    tz=timezone.utc
)

wall_min = (end - start).total_seconds() / 60

first_seconds = (
    dt(state["first_stopped"]) - start
).total_seconds()

resume_seconds = (
    dt(state["resume_finished"])
    - dt(state["resume_started"])
).total_seconds()

gpu_seconds = first_seconds + resume_seconds
gpu_cost = gpu_seconds / 3600 * state["spot_rate"]

price = LLMPrice(
    input_per_m=0.10,
    output_per_m=0.30
)

jobs = list(state["jobs"].values())

judge_cost = sum(
    judge_spend(job, price) for job in jobs
)

passed = sum(
    r["verdict"] == "PASS" for r in reviews
)

assert passed / len(reviews) < cfg["minimum_pass_rate"]

summary = {
    "records": cfg["records"],
    "completed_records": state["completed_records"],
    "outcome": "acceptance_rate_below_minimum",
    "job_ids": jobs,
    "peak_parallel_jobs": 1,
    "actual_wall_min": round(wall_min, 3),
    "total_cost_usd": round(gpu_cost + judge_cost, 6),
    "accepted_illustrations": passed,
    "reviewed_illustrations": len(reviews),
    "completed_before_interruption":
        state["completed_before_interruption"],
    "generated_on_resume":
        state["generated_on_resume"],
    "regenerated_count":
        state["regenerated_count"]
}

assert wall_min > 0

text = json.dumps(summary, indent=2)

(ROOT / "summary.json").write_text(text)

print(text)

print("\n========== COST REPORT ==========")
print("GPU seconds:", round(gpu_seconds, 2))
print("GPU estimated USD:", round(gpu_cost, 6))
print("Judge estimated USD:", round(judge_cost, 6))
print("Total estimated USD:", summary["total_cost_usd"])

print("\n========== HOMEWORK ANSWERS ==========")
print("Q1:", summary["actual_wall_min"])
print("Q2:", summary["peak_parallel_jobs"])
print("Q3:", summary["total_cost_usd"])
print("Q4:", summary["regenerated_count"])

print("\nSUMMARY SAVED")
