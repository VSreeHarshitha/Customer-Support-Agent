from langchain_chroma import Chroma
from ai_agent.rag.text_splitter import split_documents
from ai_agent.rag.embeddings import get_embeddings


def store_documents():

    chunks = split_documents()

    embeddings = get_embeddings()

    texts = []
    metadatas = []

    for chunk in chunks:

        texts.append(chunk["text"])

        metadatas.append({
            "source": chunk["source"],
            "page": chunk["page"]
        })

    # Connect to existing ChromaDB collection
    vector_store = Chroma(
        collection_name="customer_support",
        embedding_function=embeddings,
        persist_directory="./chroma_db"
    )

    # Remove old testing data
    vector_store.delete_collection()

    # Store the latest documents
    vector_store = Chroma.from_texts(
        texts=texts,
        embedding=embeddings,
        metadatas=metadatas,
        collection_name="customer_support",
        persist_directory="./chroma_db"
    )

    print("\nKnowledge Base Updated Successfully!")
    print("Total Chunks Stored:", len(texts))

    print("\nDocuments Processed:")

    for source in set(metadata["source"] for metadata in metadatas):
        print(source)


if __name__ == "__main__":

    store_documents()