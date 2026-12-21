import os
import base64, csv, json, statistics, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

# EDIT THESE SETTINGS LOCALLY. Never publish your token.
BASE_URL = os.environ["IMAGE_ENDPOINT"]
TOKEN = os.environ["IMAGE_TOKEN"]
PROMPT = 'A creative visual representation of a variable in Python, educational technical illustration, futuristic style'
CREATIVE_IDEA = 'I want to visualize the concept of a Python variable for programming learners. I chose this topic to make an abstract programming concept easier to understand.'
GPU = 'NVIDIA B300'
REGION = 'ENTER REGION FROM NEBIUS CONSOLE'
USD_PER_MINUTE = 0.22
STARTUP_SECONDS = None  # provisioning time from console/logs, if known
MODEL_LOAD_SECONDS = None  # additional model loading time, if known; no overlap with startup
HOMEWORK_URL = ''  # public repository or artifact link, fill in after publishing
COUNT = 10
SIZE = '1024x1024'
FIRST_SEED = 42


def request(path, body=None, timeout=15):
    headers = {'Authorization': f'Bearer {TOKEN}', 'Accept': 'application/json'}
    if body is not None:
        headers['Content-Type'] = 'application/json'
    req = Request(BASE_URL.rstrip('/') + path, headers=headers,
                  data=None if body is None else json.dumps(body).encode())
    with urlopen(req, timeout=timeout) as response:
        return json.load(response)


def main():
    if 'YOUR-' in BASE_URL or 'YOUR-' in TOKEN or not BASE_URL.startswith('https://'):
        raise SystemExit('Set HTTPS BASE_URL and TOKEN first.')
    if USD_PER_MINUTE < 0 or any(x is not None and x < 0 for x in (STARTUP_SECONDS, MODEL_LOAD_SECONDS)):
        raise SystemExit('Costs and times must be nonnegative.')
    root = Path(__file__).resolve().parent / 'homework1_results' / datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f')
    images = root / 'images'
    images.mkdir(parents=True)
    rows = []
    errors = []
    models = None
    ready_seconds = None
    start = time.perf_counter()
    rate = USD_PER_MINUTE / 60

    def save():
        times = [r['request_seconds'] for r in rows]
        mean = statistics.mean(times) if times else None
        elapsed = time.perf_counter() - start
        cold = STARTUP_SECONDS + MODEL_LOAD_SECONDS if STARTUP_SECONDS is not None and MODEL_LOAD_SECONDS is not None else None
        warm = mean * rate if mean is not None else None
        projected = (cold + 1000 * mean) * rate / 1000 if cold is not None and mean is not None else None
        summary = dict(model='Z-Image-Turbo', modality='image', execution='Endpoint', gpu=GPU, region=REGION,
            prompt=PROMPT, creative_idea=CREATIVE_IDEA, size=SIZE, inference_steps=9, guidance_scale=0,
            requested=COUNT, completed=len(rows), complete=len(rows)==COUNT, usd_per_minute=USD_PER_MINUTE,
            startup_seconds=STARTUP_SECONDS, model_load_seconds=MODEL_LOAD_SECONDS, readiness_probe_seconds=ready_seconds,
            client_elapsed_seconds=elapsed, mean_request_seconds=mean, min_request_seconds=min(times) if times else None,
            max_request_seconds=max(times) if times else None, total_request_seconds=sum(times),
            estimated_generation_request_cost_usd=sum(times)*rate, estimated_client_window_cost_usd=elapsed*rate,
            warm_cost_per_asset_usd=warm, warm_cost_1000_usd=warm*1000 if warm is not None else None,
            projected_cost_per_asset_at_1000_usd=projected, projected_total_1000_usd=projected*1000 if projected is not None else None,
            homework_url=HOMEWORK_URL, errors=errors, assets=rows,
            caveat='Client request latency includes network and serialization, not pure GPU inference. Actual billing may include idle time, startup and other charges. Projection assumes one cold start and sequential requests.')
        (root/'statistics.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding='utf-8')
        with (root/'statistics.csv').open('w', newline='', encoding='utf-8-sig') as f:
            w=csv.DictWriter(f, fieldnames=['number','seed','file','request_seconds','estimated_usd','bytes','utc_started'])
            w.writeheader(); w.writerows(rows)
        def fmt(x): return 'Not measured / unavailable' if x is None else f'{x:.6f}'
        report = f'''# Homework 1 — GPU Media Worker

Status: {len(rows)}/{COUNT} images generated.

1. Creative idea: {CREATIVE_IDEA}
2. Model: Z-Image-Turbo
3. Modality: Image
4. Execution: Nebius Serverless AI Endpoint
5. GPU: {GPU}; region: {REGION}
6. Mean generation request time: {fmt(mean)} seconds (client-side end-to-end).
7. Projected cost per asset at N=1000: {fmt(projected)} USD including one cold start.
   Warm-only estimate per asset: {fmt(warm)} USD.
8. Homework URL: {HOMEWORK_URL or 'ADD PUBLIC URL BEFORE SUBMISSION'}

Startup time: {fmt(STARTUP_SECONDS)} s
Model loading time: {fmt(MODEL_LOAD_SECONDS)} s
GPU rate: {USD_PER_MINUTE} USD/min
Estimated total cost at N=1000 including one cold start: {fmt(summary['projected_total_1000_usd'])} USD

Prompt: {PROMPT}

Projection formula: (startup + model load + 1000 × mean request time) × USD/sec / 1000.
Actual billing must be checked in Nebius. Missing startup/load times are not assumed to be zero.
'''
        (root/'homework_report.md').write_text(report, encoding='utf-8')

    try:
        print('STEP 1: Checking API readiness...', flush=True)
        t = time.perf_counter()
        models = request('/v1/models')
        ready_seconds = time.perf_counter()-t
        if not isinstance(models, dict) or not models.get('data'):
            raise ValueError('Unexpected /v1/models response')
        print('API ready. STEP 2: Generating images sequentially.', flush=True)
        for i in range(1, COUNT+1):
            seed = FIRST_SEED+i-1
            utc = datetime.now(timezone.utc).isoformat()
            t = time.perf_counter()
            result = request('/v1/images/generations', dict(prompt=PROMPT, size=SIZE, num_inference_steps=9, guidance_scale=0, seed=seed), timeout=300)
            seconds = time.perf_counter()-t
            raw = base64.b64decode(result['data'][0]['b64_json'], validate=True)
            if not raw.startswith(b'\x89PNG\r\n\x1a\n'):
                raise ValueError('API did not return a PNG image')
            path = images / f'image_{i:02d}.png'
            path.write_bytes(raw)
            rows.append(dict(number=i, seed=seed, file=str(path.relative_to(root)), request_seconds=seconds, estimated_usd=seconds*rate, bytes=len(raw), utc_started=utc))
            save()
            print(f'{i}/{COUNT}: {seconds:.2f} s | ${seconds*rate:.4f} | {path.name}', flush=True)
    except (Exception, KeyboardInterrupt) as e:
        message = f'{type(e).__name__}: {e}'
        if isinstance(e, HTTPError):
            message += ' | ' + e.read(2000).decode('utf-8', errors='replace')
        message = message.replace(TOKEN, '[REDACTED]').replace(BASE_URL, '[ENDPOINT]')
        errors.append(message)
        print('STOPPED:', message)
    finally:
        save()
        print('STEP 3: Reports saved to', root)
        print('IMPORTANT: Stop/delete the endpoint in Nebius now to avoid further charges.')
    return 0 if len(rows)==COUNT else 1

if __name__ == '__main__':
    raise SystemExit(main())
