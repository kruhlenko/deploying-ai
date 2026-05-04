import time
import requests
import chromadb

import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent.parent.parent / ".secrets", override=True)

from openai import OpenAI
client = OpenAI(default_headers={"x-api-key": os.getenv('API_GATEWAY_KEY')},
                api_key='any_value',
                base_url='https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1')


WIKIPEDIA_ARTICLES = [
    {"title": "Debt service coverage ratio", "slug": "Debt_service_coverage_ratio"},
    {"title": "Business loan",               "slug": "Business_loan"},
    {"title": "Working capital",             "slug": "Working_capital"},
    {"title": "Line of credit",              "slug": "Line_of_credit"},
    {"title": "Collateral (finance)",        "slug": "Collateral_(finance)"},
    {"title": "Loan-to-value ratio",         "slug": "Loan-to-value_ratio"},
    {"title": "Credit score",                "slug": "Credit_score"},
    {"title": "Term loan",                   "slug": "Term_loan"},
    {"title": "Cash flow",                   "slug": "Cash_flow"},
    {"title": "Interest rate",               "slug": "Interest_rate"},
]

COLLECTION_NAME = "sme_finance_kb"
CHROMA_PATH     = "./chroma_db"
EMBED_MODEL     = "text-embedding-3-small"
CHUNK_SIZE      = 500
CHUNK_OVERLAP   = 50

def fetch_wikipedia(title: str) -> str:
    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "prop": "extracts",
        "explaintext": True,
        "titles": title,
        "format": "json",
    }
    headers = {"User-Agent": "Embeddings/0.1"}
    resp = requests.get(url, params=params, headers=headers, timeout=15)
    resp.raise_for_status()
    pages = resp.json()["query"]["pages"]
    page = next(iter(pages.values()))
    return page.get("extract", "")

def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        if chunk.strip():
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks

def embed_texts(texts: list[str]) -> list[list[float]]:
    response = client.embeddings.create(
        model=EMBED_MODEL,
        input=texts,
    )
    return [item.embedding for item in response.data]

def build():
    print(f"Building ChromaDB collection '{COLLECTION_NAME}' at '{CHROMA_PATH}'")

    db = chromadb.PersistentClient(path=CHROMA_PATH)

    try:
        db.delete_collection(COLLECTION_NAME)
        print("Deleted existing collection.")
    except Exception:
        pass

    collection = db.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    total_chunks = 0

    for article in WIKIPEDIA_ARTICLES:
        title = article["title"]
        slug  = article["slug"]
        url   = f"https://en.wikipedia.org/wiki/{slug}"

        print(f"Fetching: {title}", flush=True)
        try:
            text = fetch_wikipedia(title)
        except Exception as e:
            print(f"FAILED ({e})")
            continue

        if not text:
            print("EMPTY, skipping")
            continue

        chunks = chunk_text(text, CHUNK_SIZE, CHUNK_OVERLAP)
        print(f"{len(chunks)} chunks", flush=True)

        batch_size = 20
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i : i + batch_size]
            embeddings = embed_texts(batch)

            ids       = [f"{slug}_{i + j}" for j in range(len(batch))]
            metadatas = [{"title": title, "url": url, "chunk_index": i + j}
                         for j in range(len(batch))]

            collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=batch,
                metadatas=metadatas,
            )
            time.sleep(0.2)

        total_chunks += len(chunks)
        print("done")

    print(f"\nDone. {total_chunks} chunks across {len(WIKIPEDIA_ARTICLES)} articles.")
    print(f"ChromaDB persisted to: {CHROMA_PATH}")


if __name__ == "__main__":
    build()