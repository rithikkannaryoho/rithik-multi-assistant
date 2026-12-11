from fastapi import APIRouter, HTTPException

from app.config import MIN_SCORE, TOP_K
from app.schemas import ChatRequest, ChatResponse, Source
from app.services import memory, vectorstore
from app.services.model_client import complete
from app.services.embeddings import embed
from app.services.prompts import load_prompt
from app.services.tool_runner import run_tools

router = APIRouter(prefix="/chat", tags=["chat"])

IDK = "I don't know."


def is_refusal(answer):
    return "i don't know" in answer.lower().replace("\u2019", "'")


@router.post("", response_model=ChatResponse)
def chat(req: ChatRequest):
    history = memory.get_history(req.session_id)
    history_text = memory.format_history(history)

    try:
        # Step 1: the model decides whether a CRM tool is needed
        tool_result = run_tools(req.message, history)
        if tool_result is not None:
            answer, sources, used = tool_result
            memory.add_exchange(req.session_id, req.message, answer)
            return ChatResponse(answer=answer, sources=sources,
                                session_id=req.session_id, tools_used=used)

        # Step 2: otherwise answer from the documents (RAG), as before
        question = req.message
        if history:
            question = complete(
                load_prompt("chat_rewrite", history=history_text, question=req.message),
                max_tokens=100,
            ) or req.message

        chunks = vectorstore.search(embed([question])[0], k=TOP_K)
        relevant = [c for c in chunks if c["score"] >= MIN_SCORE]

        if not relevant:
            answer, sources = IDK, []
        else:
            context = "\n\n".join(
                f"[{c['source']}, page {c['page'] or 'n/a'}] {c['text']}" for c in relevant
            )
            answer = complete(
                load_prompt("chat_answer", history=history_text,
                            question=question, context=context)
            )
            sources = []
            if not is_refusal(answer):
                seen = set()
                for c in relevant:
                    key = (c["source"], c["page"])
                    if key not in seen:
                        seen.add(key)
                        sources.append(Source(file=c["source"], page=c["page"] or None))
    except Exception:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=502, detail="The language model or embedding service failed. Try again.")

    memory.add_exchange(req.session_id, req.message, answer)
    return ChatResponse(answer=answer, sources=sources, session_id=req.session_id)