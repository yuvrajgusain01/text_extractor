import ollama
from app01.database.supabase_client import supabase

def generate_embedding(text: str):
    response = ollama.embeddings(
        model="nomic-embed-text",
        prompt=text
    )

    return response["embedding"]


def generate_document_embeddings(document_id:int):
    response = supabase.table("document_chunks") \
        .select("id, content") \
        .eq("document_id", document_id) \
        .execute()

    chunks = response.data

    if not chunks:
        raise ValueError("No chunks found for this document")

    for chunk in chunks:
        chunk_id = chunk["id"]
        content = chunk["content"]

        embedding = generate_embedding(content)

        supabase.table("document_chunks") \
            .update({"embedding": embedding}) \
            .eq("id", chunk_id) \
            .execute()

    return {
        "document_id": document_id,
        "total_embeddings_generated": len(chunks)
    }

def search_document(document_id: int, query: str):

    query_embedding = generate_embedding(query)

    response = supabase.rpc(
        "match_document_chunks",
        {
            "query_embedding": query_embedding,
            "match_document_id": document_id,
            "match_count": 5
        }
    ).execute()

    return response.data



