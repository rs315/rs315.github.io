from types import SimpleNamespace
from pydantic_ai import Agent
from module2 import Review, INSTRUCTIONS, judge_model

class GemmaJudge:
    def __init__(self):
        self.agent = Agent(
            judge_model(),
            output_type=str,
            model_settings={
                "temperature": 0,
                "extra_body": {
                    "response_format": {
                        "type": "json_schema",
                        "json_schema": {
                            "name": "review",
                            "schema": Review.model_json_schema()
                        }
                    }
                }
            }
        )

    async def run(self, content, usage=None):
        brief, image = content

        prompt = (
            INSTRUCTIONS
            + "\n\n"
            + brief
            + "\nReturn valid JSON with verdict, problems and fix."
            + "\nFor PASS use empty problems and an empty fix."
            + "\nFor RETRY provide problems and a non-empty fix."
        )

        result = await self.agent.run(
            [prompt, image],
            usage=usage
        )

        review = Review.model_validate_json(result.output)

        return SimpleNamespace(output=review)

def live_judge():
    return GemmaJudge()
