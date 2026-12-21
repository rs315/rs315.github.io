import sys
import json
import asyncio
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))

from batch_jobs import SpotBatch, read_rows
from batch_costs import review_picture
from gemma_adapter import live_judge

cfg = json.loads((ROOT / "config.json").read_text())

batch = SpotBatch(
    cfg["bucket"],
    run_id=cfg["run_id"]
)

state = json.loads(
    (batch.folder / "recovery-state.json").read_text()
)

orders = read_rows(ROOT / "orders.csv")

async def main():
    judge = live_judge()
    reviews = []

    for order in orders[:10]:
        label = (
            "first"
            if order["id"] in state["completed_before_interruption"]
            else "resume"
        )

        job_id = state["jobs"][label]

        brief = (
            f"Storybook scene: {order['prompt']}\n"
            f"Must show: one child receiving "
            f"{order['wishlist']}.\n"
            "The requested gift must be recognizable.\n"
            "Must not show: lettering, logos or watermarks."
        )

        result = await review_picture(
            batch,
            label,
            job_id,
            order,
            judge,
            brief=brief
        )

        reviews.append(result)

        print(
            order["id"],
            order["wishlist"],
            result["verdict"],
            flush=True
        )

        (ROOT / "initial_reviews.json").write_text(
            json.dumps(reviews, indent=2)
        )

    assert all(
        r["verdict"] in ("PASS", "RETRY")
        for r in reviews
    )

    passed = sum(
        r["verdict"] == "PASS" for r in reviews
    )

    rate = passed / len(reviews)

    print("\n========== QUALITY CHECK ==========")
    print("REVIEWED:", len(reviews))
    print("PASS:", passed)
    print("RETRY:", len(reviews)-passed)
    print("ACCEPTANCE RATE:", f"{rate:.0%}")
    print("MINIMUM REQUIRED:", "40%")

    if rate >= cfg["minimum_pass_rate"]:
        print("QUALITY GATE PASSED")
    else:
        print("STOP: ACCEPTANCE BELOW LIMIT")

asyncio.run(main())
