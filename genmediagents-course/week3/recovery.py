import sys
import json
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))

from batch_jobs import SpotBatch, read_rows
from spot_resume import (
    submit_pausing_worker,
    cancel_and_wait,
    fingerprints,
    first_snapshot,
    drawn_order_ids,
    job_info,
    picture_keys,
    TERMINAL
)

cfg = json.loads((ROOT / "config.json").read_text())
orders = read_rows(ROOT / "groups/group-01.csv")

batch = SpotBatch(
    cfg["bucket"],
    run_id=cfg["run_id"]
)

folder = batch.folder
statefile = folder / "recovery-state.json"

def save():
    temp = statefile.with_suffix(".tmp")
    temp.write_text(json.dumps(state, indent=2))
    temp.replace(statefile)

def now():
    return datetime.now(timezone.utc).isoformat()

if statefile.exists():
    state = json.loads(statefile.read_text())
else:
    state = {
        "started": None,
        "jobs": {},
        "completed_before_interruption": [],
        "generated_on_resume": [],
        "regenerated_count": None,
        "spot_rate": 0.85
    }

def check_limits():
    start = datetime.fromisoformat(state["started"])
    elapsed = (datetime.now(timezone.utc)-start).total_seconds()
    if elapsed >= cfg["deadline_minutes"] * 60:
        raise TimeoutError("Experiment deadline reached")
    if elapsed / 3600 * state["spot_rate"] >= cfg["budget_usd"]:
        raise RuntimeError("Estimated budget reached")

def wait(job_id, label, pause=False):
    while True:
        check_limits()
        status = job_info(job_id)["status"]["state"]
        count = sum(1 for _ in picture_keys(batch, label))

        print(f"{label}: {status}, pictures: {count}",
              flush=True)

        if status in TERMINAL:
            return status

        if pause and count >= cfg["pause_after"]:
            return status

        time.sleep(8)

def run():
    if state.get("recovery_verified"):
        print("RECOVERY ALREADY VERIFIED")
        return

    if not state["started"]:
        state["started"] = now()
        save()

    check_limits()

    if "first" not in state["jobs"]:
        print("SUBMITTING FIRST JOB", flush=True)

        job = submit_pausing_worker(
            batch, "first", orders,
            pause_after=cfg["pause_after"]
        )

        state["jobs"]["first"] = job
        save()

    first = state["jobs"]["first"]

    if not state.get("first_stopped"):
        try:
            wait(first, "first", pause=True)
        finally:
            print("INTERRUPTING FIRST JOB", flush=True)
            result = cancel_and_wait(first, "first")
            state["first_state"] = result
            state["first_stopped"] = now()
            save()

    before = first_snapshot(batch)

    state["completed_before_interruption"] = sorted(before)
    save()

    print("SAVED BEFORE INTERRUPTION:", sorted(before))

    remaining = [
        row for row in orders
        if row["id"] not in before
    ]

    assert 0 < len(remaining) < len(orders)

    print("REMAINING:", len(remaining), flush=True)

    check_limits()

    if "resume" not in state["jobs"]:
        print("SUBMITTING REPLACEMENT JOB", flush=True)

        state["resume_started"] = now()
        save()

        job = batch.submit("resume", remaining)

        state["jobs"]["resume"] = job
        save()

    resume = state["jobs"]["resume"]

    try:
        result = wait(resume, "resume")
    except BaseException:
        cancel_and_wait(resume, "resume")
        raise

    state["resume_state"] = result
    state["resume_finished"] = now()
    save()

    if result != "COMPLETED":
        raise RuntimeError(f"Replacement Job: {result}")

    drawn = drawn_order_ids(batch, "resume")
    originals = fingerprints(batch, "first")
    resumed = fingerprints(batch, "resume")

    expected = {r["id"] for r in remaining}
    redrawn = sorted(drawn.intersection(before))

    state["generated_on_resume"] = sorted(drawn)
    state["regenerated_count"] = len(redrawn)
    state["originals_unchanged"] = originals == before
    state["completed_records"] = len(set(originals) | set(resumed))

    state["recovery_verified"] = (
        drawn == expected
        and set(resumed) == expected
        and originals == before
        and not redrawn
        and state["completed_records"] == 25
    )

    save()

    (ROOT / "recovery-evidence.json").write_text(
        json.dumps({
            "before": before,
            "after": originals,
            "resumed": resumed,
            "state": state
        }, indent=2)
    )

    print("\n========== RECOVERY RESULTS ==========")
    print("Before interruption:", len(before))
    print("Generated on resume:", len(drawn))
    print("Redrawn:", len(redrawn))
    print("Originals unchanged:", originals == before)
    print("Completed:", state["completed_records"])
    print("VERIFIED:", state["recovery_verified"])

if __name__ == "__main__":
    print("RUN ID:", cfg["run_id"])
    print("ORDERS:", len(orders))
    print("PAUSE AFTER:", cfg["pause_after"])
    print("RUN FOLDER:", folder)

    if "--run" in sys.argv:
        run()
    else:
        print("DRY RUN OK")
        print("GPU NOT STARTED")
