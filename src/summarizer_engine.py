# Model Setup
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage
import base64
from pathlib import Path
import mimetypes
from logger import get_logger
from langchain_groq import ChatGroq
from src.config import TEXT_SUMMARIZER_MODEL_NAME, VISION_MODEL_NAME

logger = get_logger(__name__)


# Text and table summarization model
text_model = ChatGroq(model=TEXT_SUMMARIZER_MODEL_NAME, temperature=0)

# Image summarization model
vision_model = ChatGroq(model=VISION_MODEL_NAME, temperature=0)

output_parser = StrOutputParser()


def get_text_summary(text_docs):
    logger.info("Creating text summary")
    # Setup to create Summary for text
    text_prompt = """
    You are an expert document summarization assistant.

    Summarize the following text concisely.

    Instructions:
    1. Preserve important facts and information.
    2. Do not miss important names, dates or numbers.
    3. Maintain the original meaning.
    4. Do not add information that is not present.
    5. Return only the summary.

    Text:
    {text}
    """

    text_prompt_template = ChatPromptTemplate.from_template(text_prompt)

    text_summary_chain = text_prompt_template | text_model | output_parser

    # Calling LLM to create the summary for text

    text_summaries = text_summary_chain.batch(
        [doc.page_content for doc in text_docs], config={"max_concurrency": 2}
    )

    logger.info("✅ Completed generating the text summary")
    return text_summaries


def get_table_summary(table_docs):
    # Setup to create Summary for table
    logger.info("Creating Table summary")
    table_prompt = """
        You are an expert table summarization assistant.

        Summarize the following table.

        Instructions:
        1. Identify what the table represents.
        2. Highlight important values and figures.
        3. Preserve relationships between columns and rows.
        4. Mention important comparisons and trends.
        5. Do not change numerical values or units.
        6. Do not invent missing information.
        7. Return only the summary.

        Extracted Table Text:
        {table_text}

        Table HTML:
        {table_html}
    """

    table_prompt_template = ChatPromptTemplate.from_template(table_prompt)

    table_summary_chain = table_prompt_template | text_model | output_parser

    # Calling LLM to create the summary for Table

    table_inputs = [
        {
            "table_text": doc.page_content,
            "table_html": doc.metadata.get("text_as_html", "Not available"),
        }
        for doc in table_docs
    ]

    table_summaries = table_summary_chain.batch(
        table_inputs, config={"max_concurrency": 2}
    )
    logger.info("✅ Completed generating the Table summary")
    return table_summaries


# Setup to create Summary for Image
def summarize_image(doc):

    image_b64 = doc.metadata.get("image_base64")

    image_path = doc.metadata.get("image_path")

    # Get image data from file if Base64 is unavailable
    if not image_b64 and image_path:

        image_bytes = Path(image_path).read_bytes()

        image_b64 = base64.b64encode(image_bytes).decode("utf-8")

    if not image_b64:
        raise ValueError("Image data not found.")

    # Get MIME type
    mime_type = doc.metadata.get("image_mime_type")

    if not mime_type:
        mime_type = mimetypes.guess_type(image_path)[0] if image_path else None

    mime_type = mime_type or "image/jpeg"

    # Remove data URI prefix if present
    if image_b64.startswith("data:"):
        image_b64 = image_b64.split(",", 1)[1]

    message = HumanMessage(
        content=[
            {
                "type": "text",
                "text": """
                Describe this image in detail.

                Instructions:
                1. Identify the main objects and their purpose.
                2. Explain diagrams, charts or visual relationships.
                3. Extract important visible text where possible.
                4. Preserve relevant facts and labels.
                5. Do not make assumptions.
                6. Return only the description.
                """,
            },
            {"type": "image", "base64": image_b64, "mime_type": mime_type},
        ]
    )

    response = vision_model.invoke([message])

    return output_parser.invoke(response)


def get_image_summary(image_docs):
    # Calling LLM to create the summary for image
    logger.info("Creating Image summary")
    image_summaries = [summarize_image(doc) for doc in image_docs]
    logger.info("✅ Completed generating the Image summary")
    return image_summaries