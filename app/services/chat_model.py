from openai import OpenAI

from app.config import CHAT_MODEL, OPENROUTER_API_KEY

_client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
    timeout=60,
)


def complete(prompt, max_tokens=300):
    resp = _client.chat.completions.create(
        model=CHAT_MODEL,
        temperature=0,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
    )
    return resp.choices[0].message.content.strip()