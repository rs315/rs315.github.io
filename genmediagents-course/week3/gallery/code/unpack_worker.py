import gzip
import shutil
import subprocess
import sys

with gzip.open("/inputs/orders.csv.gz", "rb") as src:
    with open("/tmp/orders.csv", "wb") as dst:
        shutil.copyfileobj(src, dst)

print("CSV UNPACKED", flush=True)

subprocess.run([
    sys.executable,
    "/app/batch_inference.py",
    "--kids", "/tmp/orders.csv",
    "--n", "175",
    "--step", "text",
    "--step", "illustration",
    "--out", sys.argv[1],
    "--region", "eu-north1",
    "--platform", "gpu-h100-sxm",
    "--preset", "1gpu-16vcpu-200gb",
    "--billing", "preemptible"
], check=True)
