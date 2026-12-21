import sys
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))

from batch_jobs import SpotBatch, read_rows, write_shard
from run_limits import validate_order

cfg = json.loads((ROOT / "config.json").read_text())
orders = read_rows(ROOT / "orders.csv")

assert len(orders) == cfg["records"]
assert len({r["id"] for r in orders}) == len(orders)

for order in orders:
    validate_order(order)

batch = SpotBatch(
    cfg["bucket"],
    run_id=cfg["run_id"]
)

batch.show_account()

folder = ROOT / "groups"
folder.mkdir(exist_ok=True)

size = cfg["group_size"]
groups = {}

for pos in range(0, len(orders), size):
    label = f"group-{pos//size+1:02d}"
    rows = orders[pos:pos+size]

    write_shard(folder / f"{label}.csv", rows)

    groups[label] = [r["id"] for r in rows]

    print(
        label,
        len(rows),
        rows[0]["id"],
        "to",
        rows[-1]["id"]
    )

(ROOT / "groups.json").write_text(
    json.dumps(groups, indent=2)
)

print("TOTAL ORDERS:", len(orders))
print("TOTAL GROUPS:", len(groups))
print("MAX PARALLEL JOBS:", cfg["max_parallel_jobs"])
print("BUDGET USD:", cfg["budget_usd"])
print("DEADLINE MIN:", cfg["deadline_minutes"])
print("PREFLIGHT OK")
print("GPU NOT STARTED")
