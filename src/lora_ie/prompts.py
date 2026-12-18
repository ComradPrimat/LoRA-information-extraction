"""Build chat messages from raw cases and Markdown prompts."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROMPTS_DIR = ROOT / "prompts"

VARIANTS = ("original", "minimal", "open")


def load_prompt(name: str) -> str:
    return (PROMPTS_DIR / f"{name}.md").read_text(
        encoding="utf-8"
    ).strip()


def build_messages(
    document: str,
    schema: dict | str | None = None,
    variant: str = "original",
) -> list[dict[str, str]]:

    if variant not in VARIANTS:
        raise ValueError(f"Unknown prompt variant: {variant}")

    system = load_prompt(variant)

    if variant == "open":
        user = document
    else:
        if schema is None:
            raise ValueError("Schema is required")

        if isinstance(schema, dict):
            schema = json.dumps(schema, ensure_ascii=False)

        user = load_prompt("user").format(
            schema=schema,
            document=document,
        )

    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]

def prepare_sample(sample, variant="original"):
    return {
        "prompt": build_messages(
            document=sample["document"],
            schema=sample["schema"],
            variant=variant,
        ),
        "completion": [
            {"role": "assistant", "content": sample["extraction"]}
        ],
    }
