import sys
import json
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))

import batch_jobs as bj

parser = argparse.ArgumentParser()
parser.add_argument("--run", action="store_true")
parser.add_argument("--rate", type=float)
args = parser.parse_args()

cfg = json.loads((ROOT / "config.json").read_text())

assert cfg["run_id"] != cfg["baseline_run"]

bj.JOB_TIMEOUT = "15m"

batch = bj.SpotBatch(
    cfg["bucket"],
    run_id=cfg["run_id"]
)

orders = bj.read_rows(ROOT / "orders_remaining.csv")

assert len(orders) == 175

label = "images"
receipt = batch.folder / "images-gzip-job.json"

if receipt.exists():
    raise SystemExit("Job already submitted. Check existing job.")

prefix = f"{batch.prefix}/{label}/"

existing = batch.s3.list_objects_v2(
    Bucket=batch.bucket,
    Prefix=prefix,
    MaxKeys=1
)

if existing.get("KeyCount", 0):
    raise SystemExit("Existing results detected. Aborting.")

print("RUN:", cfg["run_id"])
print("ORDERS:", len(orders))
print("GPU:", bj.PLATFORM)
print("TIMEOUT:", bj.JOB_TIMEOUT)
print("IMAGE BUDGET:", cfg["image_budget_usd"])
print("OUTPUT:", prefix)

if not args.run:
    print("DRY RUN OK")
    print("GPU NOT STARTED")
    sys.exit(0)

if args.rate is None or not 0 < args.rate <= 3.2:
    raise SystemExit("Check current GPU hourly price.")

estimate = args.rate * 15 / 60

if estimate > cfg["image_budget_usd"] * 0.8:
    raise SystemExit("Budget protection triggered.")

print("Estimated GPU cost at timeout:", estimate)
print("SUBMITTING JOB", flush=True)

job_id = batch.submit(
    "images-gzip",
    orders[:1],
    worker_command=(
        f"/app/unpack_worker.py /data/{batch.prefix}/images"
    ),
    extra_files=(
        (ROOT / "orders.csv.gz", "/inputs/orders.csv.gz"),
        (ROOT / "unpack_worker.py", "/app/unpack_worker.py"),
    )
)

print("JOB ID:", job_id)
print("JOB SUBMITTED")
