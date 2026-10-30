from unstructured.documents.elements import CompositeElement, Table, Image as ImageEl

def get_table_html(chunks):
    """Takes the chunks and return only the table_html to create the summary"""
    tables = [chunk for chunk in chunks if isinstance(chunk, Table)]
    table_html = [html_body.metadata.text_as_html for html_body in tables]
    return table_html, tables

def get_text_with_images(chunks):
    """Takes the chunks and returns the text + Images to create the summary"""
    text_with_images = [ch for ch in chunks if isinstance(ch, CompositeElement)]
    return text_with_images

def get_images(chunks):
    """Takes the chunks and returns the image in base64 format + page on which this image is present to create the summary"""
    
    text_with_images = get_text_with_images(chunks)
    images_b64 = []
    images_pages = []

    for text in text_with_images:
        for el in text.metadata.orig_elements or []:
            if isinstance(el, ImageEl):
                
                images_b64.append(el.metadata.image_base64)
                images_pages.append(getattr(el.metadata, "page_number", None))

    return images_b64, images_pages



    