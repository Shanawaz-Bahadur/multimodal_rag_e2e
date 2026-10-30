from unstructured.partition.pdf import partition_pdf

def splitting_doc(DATA_FILE_PATH: str):
    "It returns the chunks of the provided document path"
    chunks = partition_pdf(
        filename=DATA_FILE_PATH,
        infer_table_structure=True,  # Analyze tables into structured rows and columns, extract tables from doc
        strategy="hi_res",  # Required for table inference
        extract_image_block_types=["Image"], # Add 'Table' in the list if you want to extract the table in the form of image, as we have not added in the list as we want to extract the data of the table in the exact format it is present without breaking the row and column for that it will return the table in the HTML format
        extract_image_block_to_payload=True, # If true, while extracting It will convert store the base64(Converting binary image data into a plain text string of ASCII character) format into the metadata to display it into the UI

        # Chunking Strategy
        chunking_strategy="by_title",  # To group the chunks on the basis of title
        max_characters=1000, # Maximum character a single chunk can have
        combine_text_under_n_chars=200, # If the no. of character are lesser than 200 then it will combine some more characters from next chunk
        new_after_n_chars=600, # if the no. of chars are greater than 600 then it will not accept the next chars
    )
    return chunks

print("Created")

# if __name__ == "__main__":
#     pass