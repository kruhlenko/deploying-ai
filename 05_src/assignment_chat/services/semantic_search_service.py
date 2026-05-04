import os
import chromadb

from openai import OpenAI
client = OpenAI(default_headers={"x-api-key": os.getenv('API_GATEWAY_KEY')},
                api_key='any_value',
                base_url='https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1')

COLLECTION_NAME = "sme_finance_kb"
CHROMA_PATH     = "./chroma_db"
EMBED_MODEL     = "text-embedding-3-small"

db         = None
collection = None


def _get_collection():
    global db, collection
    if collection is None:
        db         = chromadb.PersistentClient(path=CHROMA_PATH)
        collection = db.get_collection(COLLECTION_NAME)
    return collection


def search_knowledge_base(query: str, n_results: int = 3) -> str:
    try:
        collection = _get_collection()

        response = client.embeddings.create(model=EMBED_MODEL, input=[query])
        query_embedding = response.data[0].embedding

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            include=["documents", "metadatas", "distances"],
        )

        docs      = results["documents"][0]
        metadatas = results["metadatas"][0]

        if not docs:
            return "No relevant results found in the knowledge base."

        formatted = []
        for i, (doc, meta) in enumerate(zip(docs, metadatas), 1):
            formatted.append(
                f"[Result {i}] {meta['title']} (Wikipedia)\n"
                f"{doc.strip()}\n"
                f"Source: {meta['url']}"
            )
        return "\n\n".join(formatted)

    except Exception as e:
        return f"Knowledge base search failed: {str(e)}"