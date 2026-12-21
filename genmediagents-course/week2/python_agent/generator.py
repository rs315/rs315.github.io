import base64
import io
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import requests
import nebius_serverless as ns
from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "after" / "images"
OUT.mkdir(parents=True, exist_ok=True)

PROJECT = "project-e04j2y71bc002a8e6ye30f"
REGION = "eu-west2"

QUEUE = json.loads(
    (ROOT / "generation_queue.json").read_text()
)

assert len(QUEUE) == 10
assert [x["seed"] for x in QUEUE] == list(range(42, 52))

NAME = f"python-judge-{datetime.now():%Y%m%d-%H%M%S}"

endpoint = ns.Endpoint(
    name=NAME,
    image="vllm/vllm-omni:v0.24.0",
    command=[
        "sh",
        "-c",
        "vllm serve Tongyi-MAI/Z-Image-Turbo --omni --host 0.0.0.0 --port 8000"
    ],
    port=8000,
    platform="gpu-b300-sxm",
    preset="1gpu-24vcpu-346gb",
    pricing="spot",
    disk="500Gi",
    auth="token"
)

def generate(ep, item):
    payload = {
        "prompt": item["prompt"],
        "size": item["size"],
        "seed": item["seed"],
        "num_inference_steps": 9,
        "guidance_scale": 0
    }

    t = time.monotonic()

    response = requests.post(
        ep.url.rstrip("/") + "/v1/images/generations",
        headers={"Authorization": f"Bearer {ep.token}"},
        json=payload,
        timeout=(15, 180)
    )

    response.raise_for_status()

    raw = base64.b64decode(
        response.json()["data"][0]["b64_json"],
        validate=True
    )

    image = Image.open(io.BytesIO(raw))
    image.load()

    assert image.size == (1024, 1024)

    target = OUT / item["image"]
    temp = target.with_suffix(".tmp")
    image.save(temp, format="PNG")
    temp.replace(target)

    return round(time.monotonic() - t, 3)

def main():
    pending = [
        item for item in QUEUE
        if not (OUT / item["image"]).exists()
    ]

    print("Queue:", len(QUEUE))
    print("Pending:", len(pending))
    print("GPU: NVIDIA B300 Spot")
    print("Region:", REGION)
    print("Model: Z-Image-Turbo")

    if not pending:
        print("ALL IMAGES ALREADY GENERATED")
        return

    if "--run" not in sys.argv:
        print("DRY RUN OK")
        print("GPU NOT STARTED")
        return

    ep = None
    started = time.monotonic()
    stats = []
    report = ROOT / "after" / f"{NAME}.json"

    try:
        print("CREATING ENDPOINT...", flush=True)

        ep = endpoint.create(project=PROJECT)

        print("ENDPOINT ID:", ep.id, flush=True)

        ep.wait("30m", probe="/v1/models")

        if ep.status != "RUNNING":
            raise RuntimeError(f"Endpoint status: {ep.status}")

        startup = time.monotonic() - started
        print(f"MODEL READY: {startup:.1f} seconds", flush=True)

        for i, item in enumerate(pending, 1):
            print(
                f"[{i}/{len(pending)}] {item['image']}",
                flush=True
            )

            seconds = generate(ep, item)

            stats.append({
                "image": item["image"],
                "seed": item["seed"],
                "original_score": item["original_score"],
                "request_seconds": seconds
            })

            report.write_text(json.dumps({
                "model": "Z-Image-Turbo",
                "gpu": "NVIDIA B300 Spot",
                "startup_seconds": startup,
                "images": stats
            }, indent=2))

            print(f"GENERATED: {seconds:.3f}s", flush=True)

        print("GENERATION COMPLETED")

    finally:
        if ep is not None:
            print("STOPPING GPU...", flush=True)
            ep.stop()
            ep.wait("10m", until="stopped")
            print("FINAL ENDPOINT STATUS:", ep.status)

        elapsed = time.monotonic() - started
        print(f"TOTAL ELAPSED: {elapsed:.1f}s")

if __name__ == "__main__":
    main()
