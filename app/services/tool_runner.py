import json

from app.schemas import Source
from app.services import crm_client, orders_store
from app.services.model_client import chat
from app.services.prompts import load_prompt

MAX_ROUNDS = 3
ALL_TOOLS = crm_client.TOOLS + orders_store.TOOLS
FUNCTIONS = {**crm_client.FUNCTIONS, **orders_store.FUNCTIONS}


def execute(name, raw_args):
    func = FUNCTIONS.get(name)
    if func is None:
        return {"error": f"Unknown tool '{name}'. Available tools: {list(FUNCTIONS)}"}
    try:
        args = json.loads(raw_args) if raw_args else {}
    except json.JSONDecodeError:
        return {"error": "The tool arguments were not valid JSON."}
    try:
        return func(**args)
    except TypeError as e:
        return {"error": f"Bad arguments for '{name}': {e}"}


def run_tools(message, history):
    messages = (
        [{"role": "system", "content": load_prompt("chat_tools_system")}]
        + history
        + [{"role": "user", "content": message}]
    )
    used, sources = [], []

    for _ in range(MAX_ROUNDS):
        msg = chat(messages, tools=ALL_TOOLS)

        if not msg.tool_calls:
            if not used:
                return None
            return (msg.content or "").strip(), sources, used

        messages.append(msg)
        for call in msg.tool_calls:
            name, raw_args = call.function.name, call.function.arguments
            used.append(f"{name}({raw_args})")
            print(f"Tool: {name}({raw_args})")
            result = execute(name, raw_args)
            print(f"  -> {json.dumps(result)[:300]}")
            if "error" not in result:
                if name == "get_customer_details":
                    sources.append(Source(file=f"CRM customer {result.get('id')}"))
                elif name == "get_order_status":
                    sources.append(Source(file=f"Orders DB order {result.get('order_id')}"))
                elif name == "get_customer_orders":
                    sources.append(Source(file=f"Orders DB customer {result.get('customer_id')}"))
            messages.append({"role": "tool", "tool_call_id": call.id,
                             "content": json.dumps(result)})

    return "Sorry, I could not complete the lookup.", sources, used