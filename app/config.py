import os
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
EMBED_MODEL = os.getenv("EMBED_MODEL", "openai/text-embedding-3-small")
CHROMA_PATH = "chroma_db"
COLLECTION_NAME = "documents"
CHUNK_SIZE = 512
CHUNK_OVERLAP = 50
ALLOWED_EXTENSIONS = {".pdf", ".docx"}
MAX_UPLOAD_MB = 20