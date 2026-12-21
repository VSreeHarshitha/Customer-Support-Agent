import re
from rank_bm25 import BM25Okapi
from ai_agent.rag.text_splitter import split_documents


def search_documents(query):

    chunks = split_documents()

    corpus = []

    for chunk in chunks:
        words = re.findall(r"\w+", chunk["text"].lower())
        corpus.append(words)

    bm25 = BM25Okapi(corpus)

    query_words = re.findall(r"\w+", query.lower())

    scores = bm25.get_scores(query_words)

    results = []

    for i in range(len(scores)):
        results.append((scores[i], chunks[i]))

    results.sort(reverse=True, key=lambda x: x[0])

    top_results = []

    for score, chunk in results[:3]:
        top_results.append(chunk)

    return top_results


if __name__ == "__main__":

    query = input("Enter your query: ")

    results = search_documents(query)

    for result in results:

        print("\nSource:", result["source"])
        print("Page:", result["page"])
        print("Content:", result["text"])