import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

with (ROOT / "orders.csv").open() as f:
    orders = list(csv.DictReader(f))

existing = {
    p.name for p in (ROOT / "assets").iterdir()
    if (p / "illustration.png").exists()
    and (p / "card.json").exists()
}

assert len(existing) == 25
assert len(orders) == 200

scenes = [
    "a snowy Christmas garden",
    "a warm living room with a decorated Christmas tree",
    "a magical winter forest",
    "a festive village square",
    "a cozy cottage beside a fireplace",
    "a sparkling winter wonderland",
    "a beautifully decorated playroom",
    "a courtyard illuminated by Christmas lights"
]

remaining = []

for i, row in enumerate(orders):
    if row["id"] in existing:
        continue

    gift = row["wishlist"]
    age = row["age"]
    name = row["name"]

    row["prompt"] = (
        f"High-quality children's storybook illustration. "
        f"A happy {age}-year-old child receiving {gift}. "
        f"Santa Claus is handing {gift} directly to the child. "
        f"The child reaches out with both hands to accept the gift. "
        f"The exact gift is clearly visible between them, "
        f"fully unwrapped and recognizable. "
        f"Setting: {scenes[i % len(scenes)]}. "
        f"Warm cinematic Christmas lighting, detailed watercolor, "
        f"natural anatomy, joyful expressions, balanced composition. "
        f"Clean uninterrupted artwork extending to every corner. "
        f"No writing, no typography, no letters, no numbers, "
        f"no artist signature, no watermark, no logos, no borders."
    )

    row["greeting"] = (
        f"Merry Christmas, {name}! "
        f"Santa has brought you {gift}. "
        f"May your dreams come true!"
    )

    remaining.append(row)

assert len(remaining) == 175

target = ROOT / "orders_remaining.csv"

with target.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(remaining[0]))
    writer.writeheader()
    writer.writerows(remaining)

print("BASELINE PRESERVED:", len(existing))
print("NEW ORDERS:", len(remaining))
print("TOTAL:", len(existing)+len(remaining))
print("FIRST:", remaining[0])
print("LAST:", remaining[-1])
print("PREPARATION COMPLETE")
