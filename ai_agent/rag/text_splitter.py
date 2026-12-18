from langchain_text_splitters import RecursiveCharacterTextSplitter
from ai_agent.rag.document_loader import load_documents


def split_documents():

    documents = load_documents()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    chunks = []

    for document in documents:

        split_texts = text_splitter.split_text(document["text"])

        for chunk in split_texts:

            chunks.append({
                "text": chunk,
                "source": document["source"],
                "page": document["page"]
            })

    return chunks


if __name__ == "__main__":

    chunks = split_documents()

    print("Total Chunks:", len(chunks))

    for chunk in chunks[:5]:

        print("\nSource:", chunk["source"])
        print("Page:", chunk["page"])
        print("Chunk:", chunk["text"])