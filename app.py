# Command to run the application python -m streamlit run app.py

import importlib
import sys
from pathlib import Path
from typing import Any

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent
SRC_PATH = str(PROJECT_ROOT / "src")


def get_rag_handler() -> Any:
    if SRC_PATH not in sys.path:
        sys.path.insert(0, SRC_PATH)
    pipeline = importlib.reload(importlib.import_module("pipeline"))
    return pipeline.ask_rag


def get_page_number(document: Any) -> Any:
    metadata = getattr(document, "metadata", None)
    if isinstance(metadata, dict):
        return metadata.get("page_number", metadata.get("page"))
    return getattr(metadata, "page_number", None)


def get_document_text(document: Any) -> str:
    return str(getattr(document, "text", getattr(document, "page_content", document)))


def render_sources(sources: list[Any]) -> None:
    if not sources:
        return

    with st.expander(f"Sources ({len(sources)} retrieved)"):
        for index, source in enumerate(sources, start=1):
            if isinstance(source, dict):
                label = source.get("source_id", f"Source {index}")
                page = source.get("page_number")
                content_type = source.get("content_type", "unknown")
                filename = source.get("filename", "unknown")
                page_text = f" - page {page}" if page is not None else ""
                st.markdown(f"**{label}{page_text}**")
                st.caption(f"{content_type} · {filename}")
            else:
                page = get_page_number(source)
                label = f"Source {index}" + (f" - page {page}" if page is not None else "")
                st.markdown(f"**{label}**")
                st.write(get_document_text(source))


st.set_page_config(page_title="Multimodal RAG Chat", page_icon="📚", layout="centered")
st.title("📚 Chat with your documents")
st.caption("Ask questions about the document indexed in your local RAG pipeline.")

with st.sidebar:
    st.subheader("RAG backend")
    st.write("LangChain pipeline · Qdrant · Groq chat · Ollama embeddings")
    st.caption("Check that Groq credentials, Ollama embeddings, and the Qdrant vector store are available.")
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

conversation = st.empty()
question = st.chat_input("Ask a question about your documents")
if question:
    st.session_state.messages.append({"role": "user", "content": question})

    try:
        with st.spinner("Searching your documents and generating an answer..."):
            result = get_rag_handler()(question)
            if not isinstance(result, dict) or "answer" not in result or "sources" not in result:
                raise TypeError(
                    "The loaded RAG pipeline returned an invalid result. "
                    "Restart Streamlit to load the updated pipeline."
                )
            answer = str(result["answer"])
            sources = result["sources"]
    except Exception as error:
        st.error("The RAG request failed. Check GROQ_API_KEY, the configured Groq model IDs, Ollama, and Qdrant.")
        st.exception(error)
    else:
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer,
                "sources": sources,
            }
        )

with conversation.container(height=520, border=True):
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message["role"] == "assistant":
                render_sources(message.get("sources", []))
