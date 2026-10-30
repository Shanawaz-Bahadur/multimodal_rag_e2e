import importlib
import sys
from pathlib import Path
from typing import Any

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent
SRC_PATH = str(PROJECT_ROOT / "src")


@st.cache_resource
def get_rag_chain() -> Any:
    if SRC_PATH not in sys.path:
        sys.path.insert(0, SRC_PATH)
    pipeline = importlib.import_module("pipeline")
    return pipeline.chain_with_sources


def get_page_number(document: Any) -> Any:
    metadata = getattr(document, "metadata", None)
    if isinstance(metadata, dict):
        return metadata.get("page_number", metadata.get("page"))
    return getattr(metadata, "page_number", None)


def get_document_text(document: Any) -> str:
    return str(getattr(document, "text", getattr(document, "page_content", document)))


def render_sources(sources: list[Any], image_count: int) -> None:
    if not sources and not image_count:
        return

    with st.expander(f"Sources ({len(sources)} text/table chunks, {image_count} images)"):
        for index, source in enumerate(sources, start=1):
            page = get_page_number(source)
            label = f"Source {index}" + (f" - page {page}" if page is not None else "")
            st.markdown(f"**{label}**")
            st.write(get_document_text(source))
        if image_count:
            st.caption(
                f"{image_count} image(s) were retrieved. The configured answer model "
                "cannot inspect images, so they are not included in the answer."
            )


st.set_page_config(page_title="Multimodal RAG Chat", page_icon="📚", layout="centered")
st.title("📚 Chat with your documents")
st.caption("Ask questions about the document indexed in your local RAG pipeline.")

with st.sidebar:
    st.subheader("RAG backend")
    st.write("Local LangChain pipeline · Chroma · Ollama")
    st.caption("Start Ollama and make sure the configured embedding and chat models are available.")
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
            result = get_rag_chain().invoke(question)
            answer = str(result["response"])
            context = result.get("context", {})
            sources = context.get("texts", [])
            image_count = len(context.get("images", []))
    except Exception as error:
        st.error("The RAG request failed. Check that Ollama is running and the vector store is available.")
        st.exception(error)
    else:
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer,
                "sources": sources,
                "image_count": image_count,
            }
        )

with conversation.container(height=520, border=True):
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message["role"] == "assistant":
                render_sources(message.get("sources", []), message.get("image_count", 0))
