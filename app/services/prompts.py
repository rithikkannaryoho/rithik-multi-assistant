from pathlib import Path

PROMPT_DIR = Path(__file__).resolve().parent.parent / "prompts"


def load_prompt(name, **variables):
    """Read app/prompts/<name>.txt and fill {placeholders}.
    Pass retrieved text (context) last so it is never scanned for other placeholders."""
    text = (PROMPT_DIR / f"{name}.txt").read_text(encoding="utf-8")
    for key, value in variables.items():
        text = text.replace("{" + key + "}", str(value))
    return text