from langchain_chroma import Chroma
from ai_agent.rag.embeddings import get_embeddings


def search_documents(query):

    embeddings = get_embeddings()

    vector_store = Chroma(
        collection_name="customer_support",
        embedding_function=embeddings,
        persist_directory="./chroma_db"
    )

    results = vector_store.similarity_search(
        query,
        k=3
    )

    return results


if __name__ == "__main__":

    query = "When will customers receive their refund?"

    results = search_documents(query)

    for result in results:

        print("\nSource:", result.metadata["source"])
        print("Page:", result.metadata["page"])
        print("Content:", result.page_content)