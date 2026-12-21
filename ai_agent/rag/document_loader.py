import requests
import os
from pypdf import PdfReader

API_BASE_URL = os.getenv(
    "BACKEND_URL",
    "http://127.0.0.1:8000"
)


def load_documents():

    res_from_be = requests.get(f"{API_BASE_URL}/admin_get_documents")

    documents = res_from_be.json()["documents"]

    extracted_documents = []

    for document in documents:

        pdf_url = document["file_path"]

        pdf_res = requests.get(pdf_url)

        file_name = document["document_name"]

        with open(file_name, "wb") as pdf_file:
            pdf_file.write(pdf_res.content)

        pdf_reader = PdfReader(file_name)

        for page_number, page in enumerate(pdf_reader.pages):

            page_text = page.extract_text()

            if page_text:

                extracted_documents.append({
                    "text": page_text,
                    "source": document["document_name"],
                    "page": page_number + 1
                })

    return extracted_documents


if __name__ == "__main__":

    documents = load_documents()

    print("Total Pages Extracted:", len(documents))

    for document in documents:

        print("\nSource:", document["source"])
        print("Page:", document["page"])
        print(document["text"][:500])
