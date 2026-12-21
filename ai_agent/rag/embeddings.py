#from langchain_huggingface import HuggingFaceEmbeddings


#def get_embeddings():

#    embeddings = HuggingFaceEmbeddings(
#        model_name="sentence-transformers/all-MiniLM-L6-v2"
#    )

#    return embeddings


#if __name__ == "__main__":

#    embeddings = get_embeddings()

#    text = "Customers can return products within 7 days."

#    vector = embeddings.embed_query(text)

#    print("Embedding Generated Successfully")
#    print("Vector Dimensions:", len(vector))
#    print("First 10 Values:", vector[:10])