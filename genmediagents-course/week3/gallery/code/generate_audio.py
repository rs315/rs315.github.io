import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))

import batch_jobs as bj

cfg = json.loads((ROOT / "config.json").read_text())

assert cfg["run_id"] != cfg["baseline_run"]

bj.JOB_TIMEOUT = "15m"

batch = bj.SpotBatch(cfg["bucket"], run_id=cfg["run_id"])

texts = {}

for i in range(1, 201):
    kid = f"k{i:02d}"
    card = ROOT / "assets" / kid / "card.json"
    text = json.loads(card.read_text())["greeting"].strip()
    assert text
    texts[kid] = text

assert len(set(texts.values())) == 200

source = ROOT / "greetings.json"
source.write_text(json.dumps(texts, ensure_ascii=False))
assert source.stat().st_size < 65536

orders = bj.read_rows(ROOT / "orders.csv")

label = "audio"
receipt = batch.folder / "audio-job.json"

if receipt.exists():
    raise SystemExit("Audio job already submitted.")

print("MODEL: Kokoro")
print("GREETINGS:", len(texts))
print("INPUT BYTES:", source.stat().st_size)
print("GPU:", bj.PLATFORM)
print("TIMEOUT:", bj.JOB_TIMEOUT)
print("OUTPUT:", batch.prefix + "/audio/")

if "--run" not in sys.argv:
    print("DRY RUN OK")
    print("GPU NOT STARTED")
    sys.exit(0)

job_id = batch.submit(
    label,
    orders[:1],
    worker_command=(
        f"/app/audio_worker.py /data/{batch.prefix}/audio"
    ),
    extra_files=(
        (source, "/inputs/greetings.json"),
        (ROOT / "audio_worker.py", "/app/audio_worker.py"),
    )
)

print("AUDIO JOB ID:", job_id)
print("JOB SUBMITTED")
