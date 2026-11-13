from unstructured.partition.pdf import partition_pdf
from logger import get_logger

logger = get_logger(__name__)

def splitting_doc(DATA_FILE_PATH: str):
    "It returns the chunks of the provided document path"
    logger.info("Chunking Started using unstructured partition_pdf function on the data file : %s", DATA_FILE_PATH)
    chunks = partition_pdf(
        filename=DATA_FILE_PATH,
        strategy="hi_res", # Uses layout detection to identify text, tables and images.
        # Extract tables with their HTML structure
        infer_table_structure=True, # Preserves table structure in metadata.text_as_html,  Analyze tables into structured rows and columns, extract tables from doc
        # Extract images and table image crops
        extract_image_block_types=["Image", "Table"], #Specifies which visual elements to extract.
        # Store extracted images as Base64 in element metadata
        extract_image_block_to_payload=True # Stores extracted image data in Base64 format in element metadata.

        # Chunking Strategy
        # chunking_strategy="by_title",  # To group the chunks on the basis of title
        # max_characters=1000, # Maximum character a single chunk can have
        # combine_text_under_n_chars=200, # If the no. of character are lesser than 200 then it will combine some more characters from next chunk
        # new_after_n_chars=600, # if the no. of chars are greater than 600 then it will not accept the next chars
    )
    logger.info("Chunking Completed ✅")
    return chunks

print("Created")

# if __name__ == "__main__":
#     pass