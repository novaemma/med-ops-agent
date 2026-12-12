import os
from pathlib import Path
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import MarkdownHeaderTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma

BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
GUIDELINES_PATH = Path("data/guidelines.md")
CHROMA_DIR = Path(".chroma_db")

def build_or_load_vectorstore() -> Chroma:
    """Splits clinical SOPs by markdown headers and indexes them into ChromaDB."""
    embeddings = OllamaEmbeddings(base_url=BASE_URL, model=EMBED_MODEL)

    if CHROMA_DIR.exists() and any(CHROMA_DIR.iterdir()):
        return Chroma(persist_directory=str(CHROMA_DIR), embedding_function=embeddings)

    raw_text = GUIDELINES_PATH.read_text(encoding="utf-8")
    headers_to_split_on = [("#", "Category"), ("##", "SOP")]
    splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
    docs = splitter.split_text(raw_text)

    vectorstore = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        persist_directory=str(CHROMA_DIR),
    )
    return vectorstore

def retrieve_clinical_guidelines(query: str, k: int = 2) -> str:
    """Retrieves the most relevant clinical SOP sections for a given symptom query."""
    vectorstore = build_or_load_vectorstore()
    results = vectorstore.similarity_search(query, k=k)
    formatted = []
    for doc in results:
        sop_title = doc.metadata.get("SOP", "General SOP")
        formatted.append(f"[{sop_title}]\n{doc.page_content}")
    return "\n\n---\n\n".join(formatted)
