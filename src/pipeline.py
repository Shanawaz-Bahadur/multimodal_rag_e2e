from src.splitters import splitting_doc
from src.config import DATA_FILE_PATH
from src.summarizer_engine import get_text_summary, get_table_summaries, get_image_summaries
from unstructured.documents.elements import Image as ImageEl
from base64 import b64decode
import binascii
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_ollama import ChatOllama
from src.vector_store import retriever, set_ids_on_chunks
from src.config import LLM_NAME
from logger import get_logger

logger = get_logger(__name__)

def build_vector_store():
    "Split + provide the ID to each of the chunks + embed the chunk + Store it into the vector store"

    print("No store found, building one from scratch")
    chunks = splitting_doc(DATA_FILE_PATH)
    print(f"Length of the chunks is {len(chunks)} - {chunks}")

    # To create the vector store for tables
    table_summaries, tables = get_table_summaries(chunks)
    set_ids_on_chunks(tables, table_summaries)

    # To create the vector store for text
    text_summaries, text_with_images = get_text_summary(chunks)
    set_ids_on_chunks(text_with_images, text_summaries)

    # To create the vector store for images
    image_summaries, images_b64 = get_image_summaries(chunks)
    set_ids_on_chunks(images_b64, image_summaries)

    print("Summary generated - ", table_summaries, text_summaries, image_summaries)


# Creating seperate list for images and texts from retrivers
def get_image_format(image_bytes: bytes) -> str:
    """Return a recognizable image format from its file signature."""
    if image_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        return "PNG"
    if image_bytes.startswith(b"\xff\xd8\xff"):
        return "JPEG"
    if image_bytes.startswith((b"GIF87a", b"GIF89a")):
        return "GIF"
    if image_bytes.startswith(b"RIFF") and image_bytes[8:12] == b"WEBP":
        return "WebP"
    if image_bytes.startswith(b"BM"):
        return "BMP"
    if image_bytes.startswith((b"II*\x00", b"MM\x00*")):
        return "TIFF"
    return "unknown"


def parse_docs(docs):
    """Split retrieved docstore entries into base64 images vs. text/table elements."""
    logger.info("Retrieved %d documents", len(docs))

    b64, text = [], []
    for index, doc in enumerate(docs, start=1):
        if isinstance(doc, str):
            try:
                image_bytes = b64decode(doc, validate=True)
            except (binascii.Error, ValueError):
                image_bytes = None

            if image_bytes is not None:
                b64.append(doc)
                logger.info(
                    "Image %d (format=%s, encoded_chars=%d, decoded_bytes=%d); "
                    "base64 payload omitted from log",
                    len(b64),
                    get_image_format(image_bytes),
                    len(doc),
                    len(image_bytes),
                )
                continue

        metadata = getattr(doc, "metadata", None)
        page = getattr(metadata, "page_number", None)
        content = getattr(doc, "text", None)

        if content is None:
            content = getattr(doc, "page_content", str(doc))

        logger.info(
            "Document %d (type=%s, page=%s):\n%s",
            index,
            type(doc).__name__,
            page,
            content,
        )

        table_html = getattr(metadata, "text_as_html", None)
        if table_html:
            logger.debug("Document %d table HTML:\n%s", index, table_html)
        text.append(doc)
    return {"images": b64, "texts": text}

def build_prompt(kwargs):
    docs_by_type = kwargs["context"]
    user_question = kwargs["question"]

    context_text = "".join(t.text for t in docs_by_type["texts"])
    if docs_by_type["images"]:
        context_text += (
            f"\n\n[{len(docs_by_type['images'])} image(s) from the document were also retrieved as "
            "relevant, but cannot be visually interpreted here \u2014 no vision-capable model is configured.]"
        )

    prompt_template = f"""
        Answer the question based only on the following context, which can include text and tables from the document.
        No images are visually available to you, even if the question or context references figures. Do not
        invent, describe the visual appearance of, or link to any image (e.g. no markdown image syntax or URLs) \u2014
        answer using only the textual context, and say NO if the question truly requires seeing an image.
        Instead of guessing the response, If the answer isn't in the retrievd context, say I don't know 
        Context: {context_text}
        Question: {user_question}
        """
    logger.info("Final Prompt providing to the LLM: %s",ChatPromptTemplate.from_template(prompt_template).messages[0].prompt.template)
    return ChatPromptTemplate.from_template(prompt_template)

answer_model = ChatOllama(model=LLM_NAME, top_k=2, temperature=0 ).with_retry(stop_after_attempt=6, wait_exponential_jitter=True)

chain = (
    {"context": retriever | RunnableLambda(parse_docs), # Why RunnableLambda(parse_docs)?: The key reason is that parse_docs is a normal Python function, while RunnableLambda(parse_docs) converts that function into a LangChain Runnable that can participate in an LCEL chain.
     "question": RunnablePassthrough()} # RunnablePassthrough: Pass the original input through without changing it. This is necessary because the retriever consumes the question, but you also need the original question later when constructing the prompt.
    | RunnableLambda(build_prompt) # So whatever this dictionary produces is passed to build_prompt() func 
    | answer_model
    | StrOutputParser()
)

chain_with_sources = {
    "context": retriever | RunnableLambda(parse_docs),
    "question": RunnablePassthrough(),
} | RunnablePassthrough().assign(
    response=RunnableLambda(build_prompt) | answer_model | StrOutputParser()
)


def ask_rag(question: str):
    logger.info("Started asking question: %s", question)
    response = chain_with_sources.invoke(question)
    logger.info("Got the response from the LLM: %s", response["response"])
    print("Question:", question)
    print("\nResponse:", response["response"])
    print("\n--- Sources ---")
    for text in response["context"]["texts"]:
        page = getattr(text.metadata, "page_number", None)
        print(f"[text, page {page}] {text.text[:200]}...")
    for _ in response["context"]["images"]:
        print("[image retrieved, not shown to model]")
        # display_base64_image(_)

