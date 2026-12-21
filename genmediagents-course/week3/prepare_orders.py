import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[2] / "examples/mediafactory/data/kids.csv"

with SOURCE.open(encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

assert len(rows) == 200
assert len({r["id"] for r in rows}) == 200

settings = [
    "a beautiful snowy garden",
    "a cozy festive living room",
    "a magical winter forest",
    "a beautifully decorated Christmas village",
    "a warm cottage with a glowing fireplace",
    "a sparkling winter wonderland",
    "a cozy children's playroom",
    "a festive courtyard with fairy lights"
]

for i, row in enumerate(rows):
    name = row["name"]
    age = row["age"]
    gift = row["wishlist"]
    scene = settings[i % len(settings)]

    row["wish"] = f"I wish for {gift}."

    row["greeting"] = (
        f"Dear {name}, may your Christmas be filled "
        f"with happiness, wonderful adventures and {gift}!"
    )

    row["prompt"] = (
        f"A whimsical children's storybook illustration "
        f"of one happy {age}-year-old child receiving {gift} "
        f"in {scene}. "
        f"The gift, {gift}, is prominently visible and "
        f"clearly recognizable in the foreground. "
        f"Warm golden lighting, rich colors, charming "
        f"hand-painted watercolor, joyful festive atmosphere, "
        f"natural anatomy, detailed composition. "
        f"No text, no letters, no logos, no watermarks."
    )

target = ROOT / "orders.csv"

with target.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)

print("ORDERS CREATED:", len(rows))
print("UNIQUE IDS:", len({r["id"] for r in rows}))
print("FIRST ORDER:", rows[0])
print("LAST ORDER:", rows[-1])
