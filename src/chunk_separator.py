# Seperating text_docs, table_docs, image_docs with required metadata
from src.config import DATA_FILE_PATH

from langchain_core.documents import Document

def split_docs(chunks):

    text_docs = []
    table_docs = []
    image_docs = []

    for idx, element in enumerate(chunks):

        element_type = element.category
        # Common metadata
        common_metadata = {
            "source": DATA_FILE_PATH,
            "page_number": getattr(
                element.metadata, "page_number", None
            ),
            "element_type": type(element).__name__,
            "element_index": idx
        }

        # 1. Extract tables
        if element_type == "Table":
            table_html = getattr(
                element.metadata, "text_as_html", None
            )

            table_metadata = {
                **common_metadata,
                "content_type": "table"
            }

            if table_html:
                table_metadata["text_as_html"] = table_html

            # A table can also have an extracted image crop
            table_image = getattr(
                element.metadata, "image_base64", None
            )

            if table_image:
                table_metadata["image_base64"] = table_image
                table_metadata["image_mime_type"] = getattr(
                    element.metadata, "image_mime_type", "image/jpeg"
                )

            table_docs.append(
                Document(
                    page_content=element.text,
                    metadata=table_metadata
                )
            )

        # 2. Extract images
        elif element_type == "Image":

            image_base64 = getattr(
                element.metadata, "image_base64", None
            )

            image_path = getattr(
                element.metadata, "image_path", None
            )

            image_metadata = {
                **common_metadata,
                "content_type": "image",
                "image_mime_type": getattr(
                    element.metadata, "image_mime_type", "image/jpeg"
                )
            }

            if image_base64:
                image_metadata["image_base64"] = image_base64

            if image_path:
                image_metadata["image_path"] = image_path

            if not image_base64 and not image_path:
                print(f"Warning: No image payload found at element {idx}")
                continue

            image_docs.append(
                Document(
                    page_content="Image extracted from PDF.",
                    metadata=image_metadata
                )
            )

        # 3. Extract text
        else:

            text = getattr(element, "text", "")

            if text and text.strip():

                text_docs.append(
                    Document(
                        page_content=text,
                        metadata={
                            **common_metadata,
                            "content_type": "text"
                        }
                    )
                )

    return text_docs, table_docs, image_docs


# from unstructured.documents.elements import CompositeElement, Table, Image as ImageEl

# def get_table_html(chunks):
#     """Takes the chunks and return only the table_html to create the summary"""
#     tables = [chunk for chunk in chunks if isinstance(chunk, Table)]
#     table_html = [html_body.metadata.text_as_html for html_body in tables]
#     return table_html, tables

# def get_text_with_images(chunks):
#     """Takes the chunks and returns the text + Images to create the summary"""
#     text_with_images = [ch for ch in chunks if isinstance(ch, CompositeElement)]
#     return text_with_images

# def get_images(chunks):
#     """Takes the chunks and returns the image in base64 format + page on which this image is present to create the summary"""
    
#     text_with_images = get_text_with_images(chunks)
#     images_b64 = []
#     images_pages = []

#     for text in text_with_images:
#         for el in text.metadata.orig_elements or []:
#             if isinstance(el, ImageEl):
                
#                 images_b64.append(el.metadata.image_base64)
#                 images_pages.append(getattr(el.metadata, "page_number", None))

#     return images_b64, images_pages



    