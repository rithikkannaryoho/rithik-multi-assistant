from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import CHUNK_OVERLAP, CHUNK_SIZE

_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
)


def chunk_pages(pages):
    """pages: [(page, text)] -> [(page, chunk_text)]"""
    out = []
    for page, text in pages:
        for piece in _splitter.split_text(text):
            out.append((page, piece))
    return out