import json

from app.schemas import Source
from app.services import crm_client
from app.services.model_client import chat
from app.services.prompts import load_prompt

MAX_ROUNDS = 3


def run_tools(message, history):
    """Let the model decide whether to call a tool.
    Returns (answer, sources, tools_used), or None if no tool was needed (then RAG runs)."""
    messages = (
        [{"role": "system", "content": load_prompt("chat_tools_system")}]
        + history
        + [{"role": "user", "content": message}]
    )
    used, sources = [], []

    for _ in range(MAX_ROUNDS):
        msg = chat(messages, tools=crm_client.TOOLS)

        if not msg.tool_calls:
            if not used:
                return None                      # not a CRM question
            return (msg.content or "").strip(), sources, used

        messages.append(msg)
        for call in msg.tool_calls:
            name, raw_args = call.function.name, call.function.arguments
            used.append(f"{name}({raw_args})")
            print(f"Tool: {name}({raw_args})")   # shows in the uvicorn terminal
            result = crm_client.execute_tool(name, raw_args)
            print(f"  -> {json.dumps(result)}")
            if "id" in result:
                sources.append(Source(file=f"CRM customer {result['id']}"))
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result),
            })

    return "Sorry, I could not complete the CRM lookup.", sources, used