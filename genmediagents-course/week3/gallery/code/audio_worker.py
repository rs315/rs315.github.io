import json
import sys
import time
from pathlib import Path
from batch_inference import load_voice, speak

root = Path(sys.argv[1])
root.mkdir(parents=True, exist_ok=True)

texts = json.loads(Path("/inputs/greetings.json").read_text())

assert len(texts) == 200

started = time.perf_counter()

print("LOADING KOKORO", flush=True)
voice = load_voice()
print("VOICE READY", flush=True)

results = {}

for i, (kid, text) in enumerate(texts.items(), 1):
    folder = root / kid
    folder.mkdir(exist_ok=True)
    target = folder / "greeting.wav"

    if target.exists() and target.stat().st_size > 44:
        print("SKIP:", kid, flush=True)
        continue

    seconds = speak(voice, text, target)
    results[kid] = round(seconds, 3)

    print(f"[{i}/200] {kid}: {seconds:.2f}s", flush=True)

report = {
    "generated": len(results),
    "audio_seconds": sum(results.values()),
    "runtime_seconds": round(time.perf_counter()-started, 3),
    "durations": results
}

(root / "audio_metrics.json").write_text(
    json.dumps(report, indent=2)
)

print("AUDIO COMPLETED", flush=True)
