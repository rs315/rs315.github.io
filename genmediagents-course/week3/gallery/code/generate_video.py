import sys
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))

import batch_jobs as bj

cfg = json.loads((ROOT / "config.json").read_text())

assert cfg["run_id"] == "sokunov-hw3-max01"

bj.JOB_TIMEOUT = "1h"
bj.DISK_SIZE = "500Gi"

batch = bj.SpotBatch(
    cfg["bucket"],
    run_id=cfg["run_id"]
)

orders = bj.read_rows(ROOT / "orders.csv")

start = 26
end = 45

label = "video-026-045"

receipt = batch.folder / f"{label}-job.json"

if receipt.exists():
    raise SystemExit("Job already submitted")

print("MODEL: Wan")
print("GPU: H100 Spot")
print("VIDEOS:", end-start+1)
print("TIMEOUT:", bj.JOB_TIMEOUT)
print("DISK:", bj.DISK_SIZE)

job_id = batch.submit(
    label,
    orders[:1],
    worker_command=(
        f"/app/video_worker.py /data/{batch.prefix} "
        f"{start} {end}"
    ),
    extra_files=(
        (ROOT / "video_worker.py", "/app/video_worker.py"),
    )
)

print("VIDEO JOB ID:", job_id)
print("VIDEO JOB SUBMITTED")
