# Replace src/chunk_separator.py with this version.
from langchain_core.documents import Document


def split_docs(chunks, source_path: str, document_id: str, filename: str):
    text_docs, table_docs, image_docs = [], [], []

    for idx, element in enumerate(chunks):
        element_type = element.category
        common = {
            "source": source_path,
            "filename": filename,
            "document_id": document_id,
            "page_number": getattr(element.metadata, "page_number", None),
            "element_type": type(element).__name__,
            "element_index": idx,
        }

        if element_type == "Table":
            metadata = {**common, "content_type": "table"}
            table_html = getattr(element.metadata, "text_as_html", None)
            if table_html:
                metadata["text_as_html"] = table_html
            table_image = getattr(element.metadata, "image_base64", None)
            if table_image:
                metadata["image_base64"] = table_image
                metadata["image_mime_type"] = getattr(
                    element.metadata, "image_mime_type", "image/jpeg"
                )
            table_docs.append(
                Document(page_content=element.text or "", metadata=metadata)
            )

        elif element_type == "Image":
            image_base64 = getattr(element.metadata, "image_base64", None)
            image_path = getattr(element.metadata, "image_path", None)
            if not image_base64 and not image_path:
                continue
            metadata = {
                **common,
                "content_type": "image",
                "image_mime_type": getattr(
                    element.metadata, "image_mime_type", "image/jpeg"
                ),
            }
            if image_base64:
                metadata["image_base64"] = image_base64
            if image_path:
                metadata["image_path"] = image_path
            image_docs.append(
                Document(page_content="Image extracted from PDF.", metadata=metadata)
            )

        else:
            text = getattr(element, "text", "") or ""
            if text.strip():
                text_docs.append(
                    Document(
                        page_content=text,
                        metadata={**common, "content_type": "text"},
                    )
                )

    return text_docs, table_docs, image_docs
