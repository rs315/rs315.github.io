import sys
import json
import time
from pathlib import Path
from batch_inference import load_video_model, animate

root = Path(sys.argv[1])
start = int(sys.argv[2])
end = int(sys.argv[3])

source = root / "images" / "cards"
output = root / "video"

output.mkdir(parents=True, exist_ok=True)

started = time.perf_counter()

print("LOADING VIDEO MODEL", flush=True)

pipe = load_video_model()

print("VIDEO MODEL READY", flush=True)
print("LOAD SECONDS:", time.perf_counter()-started, flush=True)

results = {}

for i in range(start, end+1):
    kid = f"k{i:02d}"
    image = source / kid / "illustration.png"

    folder = output / kid
    folder.mkdir(exist_ok=True)

    target = folder / "clip.mp4"

    if target.exists() and target.stat().st_size > 10000:
        print("SKIP:", kid, flush=True)
        continue

    print("GENERATING:", kid, flush=True)

    t = time.perf_counter()
    temp = folder / "pending.mp4"

    animate(pipe, image, temp)

    assert temp.stat().st_size > 10000
    import shutil
    shutil.copyfile(temp, target)
    assert target.stat().st_size == temp.stat().st_size

    seconds = round(time.perf_counter()-t, 3)
    results[kid] = seconds

    print("COMPLETED:", kid, seconds, flush=True)

    (output / f"metrics_{start}_{end}.json").write_text(
        json.dumps({
            "generated": len(results),
            "elapsed_seconds": time.perf_counter()-started,
            "videos": results
        }, indent=2)
    )

print("VIDEO BATCH COMPLETED", flush=True)
