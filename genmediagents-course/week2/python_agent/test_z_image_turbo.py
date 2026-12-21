import os
import json
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE_URL = os.environ["IMAGE_ENDPOINT"]
TOKEN = os.environ["IMAGE_TOKEN"]

url = BASE_URL.rstrip("/") + "/v1/models"
request = Request(url, headers={
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/json"
})

start = time.monotonic()
try:
    with urlopen(request, timeout=15) as response:
        print("HTTP:", response.status)
        data = json.load(response)
        print(json.dumps(data, indent=2, ensure_ascii=False))
        if response.status == 200 and isinstance(data, dict) and data.get("data"):
            print("SUCCESS: Model API is responding.")
        else:
            print("Unexpected model list. Check endpoint.")
except HTTPError as e:
    print("HTTP ERROR:", e.code)
    print(e.read().decode("utf-8", errors="replace"))
    if e.code in (401, 403):
        print("Check endpoint token and authorization.")
    elif e.code in (502, 503, 504):
        print("Model may still be loading. Check endpoint logs.")
except (URLError, TimeoutError, ValueError) as e:
    print("ERROR:", e)
finally:
    print(f"Elapsed: {time.monotonic() - start:.2f} seconds")
