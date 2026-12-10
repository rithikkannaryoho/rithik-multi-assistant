from fastapi import FastAPI

from app.routers import chat, documents

app = FastAPI(title="Rithik Multi Assistant")
app.include_router(documents.router)
app.include_router(chat.router)


@app.get("/health")
def health():
    return {"status": "ok"}