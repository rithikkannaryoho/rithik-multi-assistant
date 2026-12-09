from collections import defaultdict, deque

from app.config import MAX_HISTORY

# session_id -> last MAX_HISTORY messages (a user + assistant pair is 2 messages)
_sessions = defaultdict(lambda: deque(maxlen=MAX_HISTORY))


def get_history(session_id):
    return list(_sessions[session_id])


def add_exchange(session_id, user_message, assistant_message):
    _sessions[session_id].append({"role": "user", "content": user_message})
    _sessions[session_id].append({"role": "assistant", "content": assistant_message})


def format_history(history):
    if not history:
        return "(none)"
    return "\n".join(f"{m['role'].capitalize()}: {m['content']}" for m in history)