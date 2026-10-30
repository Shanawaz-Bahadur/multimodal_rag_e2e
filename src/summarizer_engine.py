from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from langchain_core.output_parsers import StrOutputParser
from src.splitters import splitting_doc
from src.chunk_separator import get_text_with_images, get_table_html, get_images


def text_summary_engine():
    """
    Summary engine - To get the summary of the provided text with images and tables
    """
    prompt_text = """
    You are an assistant tasked with summarizing tables and text.
    Give a concise summary of the table or text.

    Respond only with the summary, no additional comment.
    Do not start your message by saying "Here is a summary" or anything like that.
    Just give the summary as it is.

    Table or text chunk: {element}
    """

    summarize_prompt = ChatPromptTemplate.from_template(prompt_text)
    summarize_model = ChatOllama(model="qwen3:1.7b").with_retry(stop_after_attempt=6, wait_exponential_jitter=True)
    # .with_retry() function - Explain us If the model call fails, LangChain will retry it with maximum 6 attempts, wait_exponential_jitter=True means it waits for progressively longer/randomized periods between retries.
    summarize_chain = {"element": lambda x : x} | summarize_prompt | summarize_model | StrOutputParser()

    return summarize_chain

def image_summary_engine():
    "Summary engine - To get the summary of the provided Image"
    prompt_template = """Describe the image in detail. Be specific about flow charts."""
    messages = [
        (
            "user",
            [
                {"type": "text", "text": prompt_template},
                {
                    "type": "image_url",
                    "image_url": {"url": "data:image/jpeg;base64,{image}"},
                },
            ],
        )
    ]

    prompt = ChatPromptTemplate.from_messages(messages)

    chain = prompt | ChatOllama(model="moondream:1.8b") | StrOutputParser()

    return chain


def get_text_summary(chunks):
    """
    To get the summary of the text with images provided in the form of chunks
    """
    text_with_images = get_text_with_images(chunks)
    text_summaries = text_summary_engine().batch([t.text for t in text_with_images], {"max_concurrency": 1})

    return text_summaries, text_with_images

def get_table_summaries(chunks):
    "To get the summary of the table provided in the form of chunks"
    table_html, tables = get_table_html(chunks)
    table_summaries = text_summary_engine().batch(table_html, {"max_concurrency": 1})

    return table_summaries, tables

def get_image_summaries(chunks):
    images_b64, _ = get_images(chunks)
    print("image-b64")
    chain = image_summary_engine()
    image_summaries = chain.batch(images_b64)
    print("image_summary", image_summaries)
    return image_summaries, images_b64




