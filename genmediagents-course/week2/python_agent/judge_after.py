import os
import sys
import json
import asyncio
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_ai import Agent, BinaryContent

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))

from agent_utils import MODEL_NAME, token_factory_model

load_dotenv(Path(os.environ.get("MEDIA_ENV", ".env")))

BRIEF = """
You are a professional educational illustration reviewer
and an experienced Python programming teacher.

Evaluate an illustration intended to explain the concept
of a Python variable to absolute beginners.

Evaluation criteria:

1. Conceptual correctness: a variable name refers to a value.
2. Clear and understandable visual metaphor.
3. Educational usefulness for beginners.
4. Logical relationship between visual elements.
5. Readable and meaningful text, if present.
6. No misleading Python syntax or programming concepts.
7. No distracting visual defects.

A beautiful illustration alone is insufficient.
Explain specifically what is visible in the image.
Do not invent elements that are absent.

Return PASS if the image is educationally suitable.
Otherwise return RETRY and provide a corrected,
self-contained image-generation prompt in English.

Score the image from 0 to 100.
"""

class Review(BaseModel):
    verdict: Literal["PASS", "RETRY"]
    score: int = Field(ge=0, le=100)
    description: str
    strengths: list[str]
    problems: list[str]
    improved_prompt: str

judge_agent = Agent(
    model=token_factory_model(MODEL_NAME),
    name="python_illustration_judge",
    output_type=Review,
    instructions=BRIEF
)

async def evaluate(path):
    result = await judge_agent.run([
        "Evaluate this Python educational illustration.",
        BinaryContent(
            data=Path(path).read_bytes(),
            media_type="image/png"
        )
    ])
    return result.output

async def main():
    images = sorted((ROOT / "after" / "images").glob("image_*.png"))
    assert len(images) == 10, "Expected 10 images"

    output = ROOT / "after" / "reviews"
    output.mkdir(exist_ok=True)
    records = []

    for i, image in enumerate(images, 1):
        print(f"\n[{i}/10] {image.name}", flush=True)

        target = output / f"{image.stem}.json"

        if target.exists():
            review = Review.model_validate_json(target.read_text())
        else:
            from pydantic_ai.exceptions import ModelOverloadedError
            for attempt in range(6):
                try:
                    review = await evaluate(image)
                    break
                except ModelOverloadedError:
                    if attempt == 5:
                        raise
                    delay = 15 * (attempt + 1)
                    print(f"Server overloaded. Retry in {delay}s", flush=True)
                    await asyncio.sleep(delay)
            target.write_text(
                review.model_dump_json(indent=2),
                encoding="utf-8"
            )

        print("Verdict:", review.verdict)
        print("Score:", review.score)
        print("Problems:", review.problems, flush=True)

        records.append({
            "image": image.name,
            **review.model_dump()
        })

    passed = sum(r["verdict"] == "PASS" for r in records)
    average = sum(r["score"] for r in records) / len(records)

    summary = {
        "judge_model": MODEL_NAME,
        "generator": "Z-Image-Turbo",
        "total": len(records),
        "passed": passed,
        "retry": len(records)-passed,
        "average_score": average,
        "reviews": records
    }

    (output / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\n========== FINAL RESULTS ==========")
    print("PASS:", passed)
    print("RETRY:", len(records)-passed)
    print("AVERAGE SCORE:", average)
    print("JUDGE COMPLETED")

if __name__ == "__main__":
    asyncio.run(main())
