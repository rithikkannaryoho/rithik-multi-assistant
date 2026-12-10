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
def chat(messages, tools=None, max_tokens=300):
    """Chat call that can use tools. Returns the full message (it may contain tool_calls)."""
    kwargs = {}
    if tools:
        kwargs["tools"] = tools
        kwargs["tool_choice"] = "auto"
    resp = _client.chat.completions.create(
        model=CHAT_MODEL,
        temperature=0,
        max_tokens=max_tokens,
        messages=messages,
        **kwargs,
    )
    return resp.choices[0].message