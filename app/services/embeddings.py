from openai import OpenAI

from app.config import EMBED_MODEL, OPENROUTER_API_KEY

_client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
    timeout=60,
)


def embed(texts):
    vectors = []
    for i in range(0, len(texts), 64):
        resp = _client.embeddings.create(model=EMBED_MODEL, input=texts[i:i + 64])
        vectors.extend(item.embedding for item in resp.data)
    return vectors